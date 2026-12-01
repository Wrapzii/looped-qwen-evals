#!/usr/bin/env python3
"""PyTorch reference for Looped-Qwen3.8-27B (gated_workspace) on a GPTQ int4 Qwen3.5 checkpoint.

Purpose: parity oracle for the C++/SYCL engine and a slow quality harness. Correctness
over speed: eager attention, HF torch GDN (chunked for prefill, recurrent for 1-token
decode), GPTQ weights kept packed on the device and dequantized per matmul.

Forward (T core passes, spec loop-spec.md §1):
    embed -> prelude L[0,cs) -> anchor
    pass 0: stock core L[cs,ce) on anchor -> m_0
    pass p>=1: x = Entry_p(anchor, m_{p-1}); for j: x = Mixer_pj(x, m_{p-1}); x = L[cs+j](x, LoRA_pj)
               -> m_p
    LoopCD-Hidden on m_{T-1} (omega default 0.15 if T>=3 else 0, ref prev = m_{T-2}, rms_match)
    coda L[ce,n) with ungated LoRA on the first coda_lora_layers layers iff T>1
    final norm (1+w) -> lm_head
Each virtual layer v (prelude v, pass p core j -> cs+n_core*p+j, coda k -> cs+n_core*T+k)
has its own KV / GDN-state slot. T=1 never touches the adapter.

Math conventions (checked against the checkpoint and transformers 5.15 modeling_qwen3_5):
  * decoder RMSNorms (input/post/final/q_norm/k_norm): x*rsqrt(mean(x^2)+1e-6)*(1+w), in fp32,
    cast back; GDN gated norm: plain w, normalised in fp32, cast, *w, *silu(z) in fp32.
  * adapter norms: x*rsqrt(mean(x^2)+1e-5)*w (fp32).
  * GPTQ v1 (gptqmodel): qweight int32 [in/8,out] (8 input rows per word, low nibble first),
    qzeros [G,out/8] stored as zero-1 (here all 7 -> zero 8), scales fp16 [G,out], g_idx.
    W^T[i,o] = (q[i,o] - zero[g(i),o]) * scale[g(i),o] computed in fp32, cast to act dtype.
  * LoRA: delta = (x @ A^T.act) @ (B_eff^T).act with B_eff = B*scale*gate folded in fp32.
  * mixer: (1+dk)*x + g*delta with one_plus_dk pre-folded (Zig form; vLLM's x + dk*x
    differs by fp32 rounding only).

Usage examples (see README.md):
    python looped_ref.py --model DIR --adapter ckpt_200.safetensors --T 2 --prompt "Hi" --max-new 32
    python looped_ref.py --model DIR --adapter FOLDED_DIR --T 2 --prompt-file p.txt --dump out/ --dump-tokens 32
    python looped_ref.py --model DIR --adapter zero --layers-limit 6 --core-start 2 --core-end 4 --device cpu ...
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adapter_fold as AF  # noqa: E402

DTYPES = {"bf16": torch.bfloat16, "fp16": torch.float16, "fp32": torch.float32}


# ============================================================================ config

@dataclass
class TextCfg:
    hidden: int
    inter: int
    layer_types: List[str]
    n_heads: int
    n_kv: int
    head_dim: int
    rot_dim: int
    rope_theta: float
    eps: float
    lin_nk: int
    lin_nv: int
    lin_dk: int
    lin_dv: int
    conv_k: int
    vocab: int
    attn_gate: bool = True

    @property
    def n_layers(self) -> int:
        return len(self.layer_types)

    @staticmethod
    def from_dict(d: dict) -> "TextCfg":
        t = d.get("text_config", d)
        rp = t.get("rope_parameters") or {}
        prf = float(rp.get("partial_rotary_factor", t.get("partial_rotary_factor", 1.0)))
        hd = int(t.get("head_dim") or t["hidden_size"] // t["num_attention_heads"])
        lt = t.get("layer_types")
        if not lt:
            fai = int(t.get("full_attention_interval", 4))
            lt = ["full_attention" if (i + 1) % fai == 0 else "linear_attention" for i in range(t["num_hidden_layers"])]
        return TextCfg(
            hidden=int(t["hidden_size"]), inter=int(t["intermediate_size"]), layer_types=list(lt),
            n_heads=int(t["num_attention_heads"]), n_kv=int(t["num_key_value_heads"]), head_dim=hd,
            rot_dim=int(hd * prf), rope_theta=float(rp.get("rope_theta", t.get("rope_theta", 1e7))),
            eps=float(t.get("rms_norm_eps", 1e-6)), lin_nk=int(t["linear_num_key_heads"]),
            lin_nv=int(t["linear_num_value_heads"]), lin_dk=int(t["linear_key_head_dim"]),
            lin_dv=int(t["linear_value_head_dim"]), conv_k=int(t["linear_conv_kernel_dim"]),
            vocab=int(t["vocab_size"]), attn_gate=bool(t.get("attn_output_gate", True)))

    def proj_dims(self) -> Dict[str, Tuple[int, int]]:
        H, kd, vd = self.hidden, self.lin_nk * self.lin_dk, self.lin_nv * self.lin_dv
        qo = self.n_heads * self.head_dim * (2 if self.attn_gate else 1)
        return {
            "linear_attn.in_proj_qkv": (H, 2 * kd + vd), "linear_attn.in_proj_z": (H, vd),
            "linear_attn.in_proj_a": (H, self.lin_nv), "linear_attn.in_proj_b": (H, self.lin_nv),
            "linear_attn.out_proj": (vd, H),
            "self_attn.q_proj": (H, qo), "self_attn.k_proj": (H, self.n_kv * self.head_dim),
            "self_attn.v_proj": (H, self.n_kv * self.head_dim),
            "self_attn.o_proj": (self.n_heads * self.head_dim, H),
            "mlp.gate_proj": (H, self.inter), "mlp.up_proj": (H, self.inter), "mlp.down_proj": (self.inter, H),
        }


# ============================================================================ linear (dense or GPTQ)

_SHIFTS = torch.arange(0, 32, 4, dtype=torch.int32)


def unpack_int4_rows(qw: torch.Tensor) -> torch.Tensor:
    """[in/8, n] int32 -> [in, n] int32 (row 8*r+k from bits 4k of qw[r])."""
    sh = _SHIFTS.to(qw.device).view(1, 8, 1)
    return ((qw.unsqueeze(1) >> sh) & 15).reshape(qw.shape[0] * 8, qw.shape[1])


def unpack_int4_cols(qz: torch.Tensor) -> torch.Tensor:
    """[G, n/8] int32 -> [G, n] int32 (col 8*c+k from bits 4k of qz[:, c])."""
    sh = _SHIFTS.to(qz.device).view(1, 1, 8)
    return ((qz.unsqueeze(2) >> sh) & 15).reshape(qz.shape[0], qz.shape[1] * 8)


def pack_gptq(w: torch.Tensor, group: int = 128, bits: int = 4) -> Dict[str, torch.Tensor]:
    """RTN sym int4 GPTQ-v1 packing of a dense [out, in] weight (tests only)."""
    out_f, in_f = w.shape
    wt = w.t().float()  # [in, out]
    G = in_f // group
    wg = wt.reshape(G, group, out_f)
    scale = (wg.abs().amax(1) / 7.0).clamp_min(1e-8).half()  # [G, out]
    q = torch.clamp(torch.round(wg / scale.float().unsqueeze(1)) + 8, 0, 15).to(torch.int32).reshape(in_f, out_f)
    qw = torch.zeros(in_f // 8, out_f, dtype=torch.int64)
    for k in range(8):
        qw |= (q[k::8].to(torch.int64) << (4 * k))
    qz = torch.zeros(G, out_f // 8, dtype=torch.int64)
    for k in range(8):
        qz |= (torch.full((G, out_f // 8), 7, dtype=torch.int64) << (4 * k))
    to32 = lambda x: torch.where(x >= (1 << 31), x - (1 << 32), x).to(torch.int32)
    return {"qweight": to32(qw), "qzeros": to32(qz), "scales": scale,
            "g_idx": (torch.arange(in_f) // group).to(torch.int32)}


class _DequantMM(torch.autograd.Function):
    """y = x @ W^T for a packed GPTQ Linear under autograd (training: train_loop.py).

    Saves nothing but a reference to the packed Linear: backward re-dequantizes W column chunk by column chunk
    (grad_x = grad_y @ W), so a frozen int4 weight never sits in the autograd graph as a bf16 copy.
    """

    @staticmethod
    def forward(ctx, x, lin):
        ctx.lin = lin
        return lin._mm(x)

    @staticmethod
    def backward(ctx, gy):
        lin = ctx.lin
        if not ctx.needs_input_grad[0]:
            return None, None
        gx = None
        for c in range(0, lin.out_f, lin.chunk):
            c1 = min(c + lin.chunk, lin.out_f)
            part = gy[..., c:c1] @ lin.weight_t(gy.dtype, c, c1).t()
            gx = part if gx is None else gx + part
        return gx, None


class Linear:
    """y = x @ W^T (+ LoRA delta). W dense [out,in] or GPTQ packed (dequantized per call)."""

    def __init__(self, in_f: int, out_f: int, *, dense: Optional[torch.Tensor] = None,
                 gptq: Optional[Dict[str, torch.Tensor]] = None, chunk_cols: int = 8192):
        self.in_f, self.out_f, self.chunk = in_f, out_f, chunk_cols
        self.dense = dense
        if gptq is not None:
            self.qweight = gptq["qweight"]
            self.scales = gptq["scales"]
            # v1 checkpoint format: stored zero = zero - 1
            self.zeros = (unpack_int4_cols(gptq["qzeros"]) + 1).to(torch.uint8)
            G = self.scales.shape[0]
            gi = gptq.get("g_idx")
            gs = in_f // G
            self.g_idx = None
            if gi is not None and not bool((gi.cpu().long() == torch.arange(in_f) // gs).all()):
                self.g_idx = gi.long()
            self.group = gs
        else:
            self.qweight = None
        assert dense is not None or gptq is not None

    def weight_t(self, dtype, c0: int = 0, c1: Optional[int] = None) -> torch.Tensor:
        """W^T[:, c0:c1] in `dtype` ([in, c1-c0])."""
        c1 = self.out_f if c1 is None else c1
        if self.qweight is None:
            return self.dense[c0:c1].t().to(dtype)
        q = unpack_int4_rows(self.qweight[:, c0:c1]).float()
        s = self.scales[:, c0:c1].float()
        z = self.zeros[:, c0:c1].float()
        if self.g_idx is None:
            G = s.shape[0]
            w = (q.view(G, self.group, -1) - z.unsqueeze(1)) * s.unsqueeze(1)
            w = w.reshape(self.in_f, -1)
        else:
            w = (q - z[self.g_idx]) * s[self.g_idx]
        return w.to(dtype)

    def dense_weight(self) -> torch.Tensor:
        """Dequantized [out, in] fp32 (tests)."""
        return self.weight_t(torch.float32).t().contiguous()

    def _mm(self, x: torch.Tensor) -> torch.Tensor:
        if self.out_f <= self.chunk:
            return x @ self.weight_t(x.dtype)
        return torch.cat([x @ self.weight_t(x.dtype, c, min(c + self.chunk, self.out_f))
                          for c in range(0, self.out_f, self.chunk)], -1)

    def to_dense_(self, dtype) -> "Linear":
        """Dequantize once and keep W dense [out,in] in `dtype` (train_loop.py --base-bf16)."""
        if self.qweight is not None:
            self.dense = self.weight_t(dtype).t().contiguous()
            self.qweight = self.scales = self.zeros = self.g_idx = None
        return self

    def __call__(self, x: torch.Tensor, lora: Optional[Callable] = None) -> torch.Tensor:
        if self.qweight is None:
            y = x @ self.dense.t().to(x.dtype)
        elif torch.is_grad_enabled() and x.requires_grad:
            y = _DequantMM.apply(x, self)
        else:
            y = self._mm(x)
        if lora is not None:
            y = y + lora(x)
        return y


# ============================================================================ caches

class GDNState:
    def __init__(self):
        self.conv: Optional[torch.Tensor] = None  # [B, conv_dim, K-1] pre-conv inputs
        self.rec: Optional[torch.Tensor] = None   # [B, nv, dk, dv] fp32


class KVState:
    def __init__(self):
        self.k: Optional[torch.Tensor] = None     # [B, n_kv, L, hd]
        self.v: Optional[torch.Tensor] = None

    @property
    def length(self) -> int:
        return 0 if self.k is None else self.k.shape[2]


class LoopCache:
    """Slots: prelude cs + T*n_core + coda. Slot index == virtual layer index."""

    def __init__(self, model: "LoopedModel", T: int):
        self.T = T
        self.slots = []
        self.kinds = []
        for v in range(model.n_virtual(T)):
            kind = model.cfg.layer_types[model.phys_of(v, T)]
            self.kinds.append(kind)
            self.slots.append(GDNState() if kind == "linear_attention" else KVState())
        self.pos = 0  # tokens already in the cache


# ============================================================================ math (mirrors transformers Qwen3.5)

def qwen_rmsnorm(x: torch.Tensor, w: torch.Tensor, eps: float) -> torch.Tensor:
    xf = x.float()
    out = xf * torch.rsqrt(xf.pow(2).mean(-1, keepdim=True) + eps)
    return (out * (1.0 + w.float())).type_as(x)


def gated_rmsnorm(x: torch.Tensor, z: torch.Tensor, w: torch.Tensor, eps: float) -> torch.Tensor:
    dt = x.dtype
    h = x.float()
    h = h * torch.rsqrt(h.pow(2).mean(-1, keepdim=True) + eps)
    h = w * h.to(dt)
    h = h * F.silu(z.float())
    return h.to(dt)


def std_rmsnorm(x: torch.Tensor, w: torch.Tensor, eps: float = 1e-5) -> torch.Tensor:
    return x * torch.rsqrt(torch.mean(x * x, dim=-1, keepdim=True) + eps) * w


def rms_match(src: torch.Tensor, ref: torch.Tensor, eps: float = 1e-6) -> torch.Tensor:
    sf, rf = src.float(), ref.float()
    s = torch.sqrt(torch.mean(sf * sf, -1, keepdim=True) + eps)
    r = torch.sqrt(torch.mean(rf * rf, -1, keepdim=True) + eps)
    return sf * (r / s)


def l2norm(x, dim=-1, eps=1e-6):
    return x * torch.rsqrt((x * x).sum(dim=dim, keepdim=True) + eps)


def chunk_gated_delta_rule(query, key, value, g, beta, chunk_size=64, initial_state=None):
    """transformers torch_chunk_gated_delta_rule (use_qk_l2norm_in_kernel=True), returns final state."""
    initial_dtype = query.dtype
    query = l2norm(query, dim=-1, eps=1e-6)
    key = l2norm(key, dim=-1, eps=1e-6)
    query, key, value, beta, g = [x.transpose(1, 2).contiguous().to(torch.float32) for x in (query, key, value, beta, g)]
    batch_size, num_heads, sequence_length, k_head_dim = key.shape
    v_head_dim = value.shape[-1]
    pad_size = (chunk_size - sequence_length % chunk_size) % chunk_size
    query = F.pad(query, (0, 0, 0, pad_size))
    key = F.pad(key, (0, 0, 0, pad_size))
    value = F.pad(value, (0, 0, 0, pad_size))
    beta = F.pad(beta, (0, pad_size))
    g = F.pad(g, (0, pad_size))
    total_sequence_length = sequence_length + pad_size
    scale = 1 / (query.shape[-1] ** 0.5)
    query = query * scale
    v_beta = value * beta.unsqueeze(-1)
    k_beta = key * beta.unsqueeze(-1)
    query, key, value, k_beta, v_beta = [
        x.reshape(x.shape[0], x.shape[1], -1, chunk_size, x.shape[-1]) for x in (query, key, value, k_beta, v_beta)]
    g = g.reshape(g.shape[0], g.shape[1], -1, chunk_size)
    mask = torch.triu(torch.ones(chunk_size, chunk_size, dtype=torch.bool, device=query.device), diagonal=0)
    g = g.cumsum(dim=-1)
    decay_mask = ((g.unsqueeze(-1) - g.unsqueeze(-2)).tril().exp().float()).tril()
    attn = -((k_beta @ key.transpose(-1, -2)) * decay_mask).masked_fill(mask, 0)
    for i in range(1, chunk_size):
        row = attn[..., i, :i].clone()
        sub = attn[..., :i, :i].clone()
        attn[..., i, :i] = row + (row.unsqueeze(-1) * sub).sum(-2)
    attn = attn + torch.eye(chunk_size, dtype=attn.dtype, device=attn.device)
    value = attn @ v_beta
    k_cumdecay = attn @ (k_beta * g.exp().unsqueeze(-1))
    last = (torch.zeros(batch_size, num_heads, k_head_dim, v_head_dim, dtype=value.dtype, device=value.device)
            if initial_state is None else initial_state.to(value))
    out = torch.zeros_like(value)
    mask = torch.triu(torch.ones(chunk_size, chunk_size, dtype=torch.bool, device=query.device), diagonal=1)
    for i in range(0, total_sequence_length // chunk_size):
        q_i, k_i, v_i = query[:, :, i], key[:, :, i], value[:, :, i]
        a = q_i @ k_i.transpose(-1, -2) * decay_mask[:, :, i]
        v_prime = k_cumdecay[:, :, i] @ last
        v_new = v_i - v_prime
        attn_inter = (q_i * g[:, :, i, :, None].exp()) @ last
        out[:, :, i] = attn_inter + a @ v_new
        last = last * g[:, :, i, -1, None, None].exp() + (
            k_i * (g[:, :, i, -1, None] - g[:, :, i]).exp()[..., None]).transpose(-1, -2) @ v_new
    out = out.reshape(out.shape[0], out.shape[1], -1, out.shape[-1])[:, :, :sequence_length]
    return out.transpose(1, 2).contiguous().to(initial_dtype), last


def recurrent_gated_delta_rule(query, key, value, g, beta, initial_state=None):
    """transformers torch_recurrent_gated_delta_rule (use_qk_l2norm_in_kernel=True)."""
    initial_dtype = query.dtype
    query = l2norm(query, dim=-1, eps=1e-6)
    key = l2norm(key, dim=-1, eps=1e-6)
    query, key, value, beta, g = [x.transpose(1, 2).contiguous().to(torch.float32) for x in (query, key, value, beta, g)]
    B, Hh, S, dk = key.shape
    dv = value.shape[-1]
    query = query * (1 / (query.shape[-1] ** 0.5))
    out = torch.zeros(B, Hh, S, dv, dtype=value.dtype, device=value.device)
    st = (torch.zeros(B, Hh, dk, dv, dtype=value.dtype, device=value.device)
          if initial_state is None else initial_state.to(value))
    for i in range(S):
        q_t, k_t, v_t = query[:, :, i], key[:, :, i], value[:, :, i]
        g_t = g[:, :, i].exp().unsqueeze(-1).unsqueeze(-1)
        beta_t = beta[:, :, i].unsqueeze(-1)
        st = st * g_t
        kv_mem = (st * k_t.unsqueeze(-1)).sum(dim=-2)
        delta = (v_t - kv_mem) * beta_t
        st = st + k_t.unsqueeze(-1) * delta.unsqueeze(-2)
        out[:, :, i] = (st * q_t.unsqueeze(-1)).sum(dim=-2)
    return out.transpose(1, 2).contiguous().to(initial_dtype), st


def rotate_half(x):
    x1, x2 = x[..., : x.shape[-1] // 2], x[..., x.shape[-1] // 2:]
    return torch.cat((-x2, x1), dim=-1)


# ============================================================================ layers

class Layer:
    """One physical Qwen3.5 decoder layer (weights only; state lives in LoopCache)."""

    def __init__(self, cfg: TextCfg, idx: int, get: Callable[[str], Optional[torch.Tensor]],
                 lin: Callable[[str], Linear]):
        self.cfg, self.idx = cfg, idx
        self.kind = cfg.layer_types[idx]
        self.sdpa = False  # train_loop.py sets it: SDPA for a cache-free full-sequence forward
        self.gdn_chunk = None  # optional drop-in for chunk_gated_delta_rule (train_loop.py --gdn-kernel fla)
        self.in_norm = get("input_layernorm.weight")
        self.post_norm = get("post_attention_layernorm.weight")
        self.gate_proj, self.up_proj, self.down_proj = lin("mlp.gate_proj"), lin("mlp.up_proj"), lin("mlp.down_proj")
        if self.kind == "linear_attention":
            self.in_proj_qkv = lin("linear_attn.in_proj_qkv")
            self.in_proj_z = lin("linear_attn.in_proj_z")
            self.in_proj_a = lin("linear_attn.in_proj_a")
            self.in_proj_b = lin("linear_attn.in_proj_b")
            self.out_proj = lin("linear_attn.out_proj")
            self.conv_w = get("linear_attn.conv1d.weight")  # [C, 1, K]
            self.A_log = get("linear_attn.A_log")
            self.dt_bias = get("linear_attn.dt_bias")
            self.gnorm = get("linear_attn.norm.weight")
        else:
            self.q_proj, self.k_proj = lin("self_attn.q_proj"), lin("self_attn.k_proj")
            self.v_proj, self.o_proj = lin("self_attn.v_proj"), lin("self_attn.o_proj")
            self.q_norm, self.k_norm = get("self_attn.q_norm.weight"), get("self_attn.k_norm.weight")

    # --------------------------------------------------------------- GDN
    def gdn(self, x, st: GDNState, lora: dict, gdn_mode: str):
        c = self.cfg
        B, S, _ = x.shape
        kd, vd = c.lin_nk * c.lin_dk, c.lin_nv * c.lin_dv
        qkv = self.in_proj_qkv(x, lora.get("linear_attn.in_proj_qkv")).transpose(1, 2)  # [B, C, S]
        z = self.in_proj_z(x).reshape(B, S, -1, c.lin_dv)
        b = self.in_proj_b(x, lora.get("linear_attn.in_proj_b"))
        a = self.in_proj_a(x, lora.get("linear_attn.in_proj_a"))
        K = c.conv_k
        first = st.rec is None
        prev = st.conv if st.conv is not None else torch.zeros(B, qkv.shape[1], K - 1, dtype=qkv.dtype, device=qkv.device)
        xin = torch.cat([prev, qkv], -1)
        st.conv = xin[:, :, -(K - 1):].clone()
        w = self.conv_w.squeeze(1)
        conv = F.conv1d(xin.to(w.dtype), w.unsqueeze(1), None, padding=0, groups=xin.shape[1])[:, :, -S:]
        qkv = F.silu(conv).to(x.dtype).transpose(1, 2)
        q, k, v = torch.split(qkv, [kd, kd, vd], -1)
        q = q.reshape(B, S, -1, c.lin_dk)
        k = k.reshape(B, S, -1, c.lin_dk)
        v = v.reshape(B, S, -1, c.lin_dv)
        beta = b.sigmoid()
        g = -self.A_log.float().exp() * F.softplus(a.float() + self.dt_bias)
        rep = c.lin_nv // c.lin_nk
        if rep > 1:
            q = q.repeat_interleave(rep, dim=2)
            k = k.repeat_interleave(rep, dim=2)
        use_rec = gdn_mode == "recurrent" or (gdn_mode == "auto" and S == 1 and not first)
        fn = recurrent_gated_delta_rule if use_rec else (self.gdn_chunk or chunk_gated_delta_rule)
        o, st.rec = fn(q, k, v, g=g, beta=beta, initial_state=st.rec)
        o = gated_rmsnorm(o.reshape(-1, c.lin_dv), z.reshape(-1, c.lin_dv), self.gnorm, c.eps)
        return self.out_proj(o.reshape(B, S, -1), lora.get("linear_attn.out_proj"))

    # --------------------------------------------------------------- attention
    def attn(self, x, st: KVState, rope, lora: dict):
        c = self.cfg
        B, S, _ = x.shape
        hd = c.head_dim
        qg = self.q_proj(x, lora.get("self_attn.q_proj"))
        if c.attn_gate:
            q, gate = torch.chunk(qg.view(B, S, -1, hd * 2), 2, dim=-1)
            gate = gate.reshape(B, S, -1)
        else:
            q, gate = qg.view(B, S, -1, hd), None
        q = qwen_rmsnorm(q, self.q_norm, c.eps).transpose(1, 2)
        k = qwen_rmsnorm(self.k_proj(x, lora.get("self_attn.k_proj")).view(B, S, -1, hd), self.k_norm, c.eps).transpose(1, 2)
        v = self.v_proj(x, lora.get("self_attn.v_proj")).view(B, S, -1, hd).transpose(1, 2)
        cos, sin = rope  # [S, rot]
        cos, sin = cos[None, None], sin[None, None]
        r = cos.shape[-1]
        q = torch.cat([q[..., :r] * cos + rotate_half(q[..., :r]) * sin, q[..., r:]], -1)
        k = torch.cat([k[..., :r] * cos + rotate_half(k[..., :r]) * sin, k[..., r:]], -1)
        past = st.length
        st.k = k if st.k is None else torch.cat([st.k, k], 2)
        st.v = v if st.v is None else torch.cat([st.v, v], 2)
        rep = c.n_heads // c.n_kv
        kk = st.k.repeat_interleave(rep, dim=1)
        vv = st.v.repeat_interleave(rep, dim=1)
        if self.sdpa and past == 0:
            # training (train_loop.py): fused causal attention, no [S,S] fp32 score matrix kept for backward
            o = F.scaled_dot_product_attention(q, kk, vv, is_causal=True, scale=hd ** -0.5)
            o = o.transpose(1, 2).reshape(B, S, -1)
        else:
            w = torch.matmul(q, kk.transpose(2, 3)) * (hd ** -0.5)
            L = kk.shape[2]
            qpos = torch.arange(past, past + S, device=x.device)[:, None]
            kpos = torch.arange(L, device=x.device)[None, :]
            w = w.masked_fill(kpos > qpos, float("-inf"))
            w = torch.softmax(w, dim=-1, dtype=torch.float32).to(q.dtype)
            o = torch.matmul(w, vv).transpose(1, 2).reshape(B, S, -1)
        if gate is not None:
            o = o * torch.sigmoid(gate)
        return self.o_proj(o, lora.get("self_attn.o_proj"))

    def __call__(self, h, st, rope, lora: Optional[dict] = None, gdn_mode: str = "auto"):
        lora = lora or {}
        res = h
        x = qwen_rmsnorm(h, self.in_norm, self.cfg.eps)
        x = self.gdn(x, st, lora, gdn_mode) if self.kind == "linear_attention" else self.attn(x, st, rope, lora)
        h = res + x
        res = h
        x = qwen_rmsnorm(h, self.post_norm, self.cfg.eps)
        x = self.down_proj(F.silu(self.gate_proj(x)) * self.up_proj(x, lora.get("mlp.up_proj")),
                           lora.get("mlp.down_proj"))
        return res + x


# ============================================================================ adapter (folded form)

def _lora_fn(a_t: torch.Tensor, b_t: torch.Tensor):
    def f(x):
        return (x @ a_t.to(x.dtype)) @ b_t.to(x.dtype)
    return f


class LoopAdapter:
    """Pre-folded adapter for one T (from adapter_fold.fold or a folded dir)."""

    def __init__(self, lora: Dict[str, torch.Tensor], loop: Dict[str, torch.Tensor], cfg: dict,
                 device, act_dtype):
        self.cfg = cfg
        self.T = int(cfg["T"])
        self.cs, self.ce = int(cfg["core_start"]), int(cfg["core_end"])
        self.n_core = self.ce - self.cs
        dev = device
        self.loop = {k: v.float().to(dev) for k, v in loop.items()}
        # LoRA: virtual layer -> module -> callable; stored transposed in the activation dtype
        self.lora: Dict[int, Dict[str, Callable]] = {}
        pfx = AF.PEFT_PREFIX
        for k in lora:
            if not k.endswith(".lora_A.weight"):
                continue
            rest = k[len(pfx):]
            v, mod = rest.split(".", 1)
            mod = mod[: -len(".lora_A.weight")]
            A = lora[k].float()
            Bm = lora[k.replace(".lora_A.weight", ".lora_B.weight")].float()
            a_t = A.t().to(act_dtype).contiguous().to(dev)
            b_t = Bm.t().to(act_dtype).contiguous().to(dev)
            self.lora.setdefault(int(v), {})[mod] = _lora_fn(a_t, b_t)
        if self.T > 1:
            L = self.loop
            self.entry_a_t = L["loop.entry.entry_a"].t().contiguous()
            self.entry_b_t = L["loop.entry.entry_b"].t().contiguous()
            self.mix_a_t = [L[f"loop.core{j}.mixer.mix_a"].t().contiguous() for j in range(self.n_core)]
            self.mix_b_t = [L[f"loop.core{j}.mixer.mix_b"].t().contiguous() for j in range(self.n_core)]

    @property
    def omega(self) -> float:
        return float(self.cfg.get("loop_cd_omega", 0.0))

    def entry(self, p: int, anchor: torch.Tensor, m_prev: torch.Tensor) -> torch.Tensor:
        L = self.loop
        af, sf = anchor.float(), m_prev.float()
        ns = std_rmsnorm(sf, L["loop.entry.norm_s"])
        na = std_rmsnorm(af, L["loop.entry.norm_a"])
        s_hat = rms_match(ns, af)
        delta = (torch.cat([ns, na], -1) @ self.entry_a_t) @ self.entry_b_t
        out = af + L[f"loop.p{p}.entry.gs"] * (s_hat - af) + L[f"loop.p{p}.entry.gm"] * delta
        return out.to(anchor.dtype)

    def mixer_delta(self, j: int, m_prev: torch.Tensor) -> torch.Tensor:
        u = std_rmsnorm(m_prev.float(), self.loop[f"loop.core{j}.mixer.norm"])
        return (u @ self.mix_a_t[j]) @ self.mix_b_t[j]

    def mixer(self, p: int, j: int, x: torch.Tensor, delta: torch.Tensor) -> torch.Tensor:
        xf = x.float()
        out = self.loop[f"loop.p{p}.core{j}.one_plus_dk"] * xf + self.loop[f"loop.p{p}.core{j}.g"] * delta
        return out.to(x.dtype)

    def layer_lora(self, v: int) -> Optional[dict]:
        return self.lora.get(v)


def load_adapter(spec: str, T: int, *, model_cfg: TextCfg, core_start: int, core_end: int,
                 coda_lora_layers: Optional[int], omega: Optional[float], cd_ref: str, cd_rms: bool,
                 device, act_dtype, seed: int = 0) -> Optional[LoopAdapter]:
    """spec: released .safetensors | folded dir | 'zero' | 'random[:seed]' | 'none'."""
    if T <= 1 or spec in (None, "", "none"):
        return None
    n_core = core_end - core_start
    over = dict(n_core=n_core, n_coda_lora=coda_lora_layers)
    if spec == "zero" or spec.startswith("random"):
        n_coda = min(12 if coda_lora_layers is None else coda_lora_layers, model_cfg.n_layers - core_end)
        raw = AF.make_raw_adapter(
            hidden=model_cfg.hidden, layer_kinds_core=model_cfg.layer_types[core_start:core_end],
            layer_kinds_coda=model_cfg.layer_types[core_end:core_end + n_coda], proj_dims=model_cfg.proj_dims(),
            mode="zero" if spec == "zero" else "random",
            seed=int(spec.split(":")[1]) if ":" in spec else seed)
        meta = {"loop_config": {"core_start": core_start, "core_end": core_end, "coda_lora_layers": n_coda},
                "T_max": 4}
        lora, loop, cfg = AF.fold(raw, meta, T, loop_cd_omega=omega, loop_cd_ref=cd_ref,
                                  loop_cd_rms_match=cd_rms, source=spec, **over)
    elif Path(spec).is_dir():
        lora, loop, cfg = AF.read_dir(spec)
        if int(cfg["T"]) != T:
            raise ValueError(f"folded dir {spec} is for T={cfg['T']}, requested T={T}")
        if omega is not None:
            cfg["loop_cd_omega"] = float(omega)
    else:
        raw = AF.load_safetensors(spec)
        meta = AF.read_meta(spec)
        meta.setdefault("loop_config", {})
        meta["loop_config"] = dict(meta["loop_config"], core_start=core_start)
        lora, loop, cfg = AF.fold(raw, meta, T, loop_cd_omega=omega, loop_cd_ref=cd_ref,
                                  loop_cd_rms_match=cd_rms, source=os.path.basename(spec), **over)
        del raw
    if int(cfg["core_start"]) != core_start or int(cfg["core_end"]) != core_end:
        raise ValueError(f"adapter core range {cfg['core_start']}..{cfg['core_end']} != model {core_start}..{core_end}")
    return LoopAdapter(lora, loop, cfg, device, act_dtype)


# ============================================================================ model

class LazyEmbedding:
    """Row reader over the safetensors file (CPU smoke runs; avoids a 2.5 GB host copy)."""

    def __init__(self, path: str, key: str):
        from safetensors import safe_open
        self.f = safe_open(path, framework="pt", device="cpu")
        self.key = key
        self.sl = self.f.get_slice(key)

    def __getitem__(self, ids: torch.Tensor) -> torch.Tensor:
        flat = ids.reshape(-1).tolist()
        rows = torch.stack([self.sl[i:i + 1][0] for i in flat])
        return rows.reshape(*ids.shape, -1)


class LoopedModel:
    def __init__(self, cfg: TextCfg, layers: List[Layer], embed, norm_w: torch.Tensor, lm_head: Linear,
                 device, dtype, core_start: int, core_end: int):
        self.cfg, self.layers, self.embed, self.norm_w, self.lm_head = cfg, layers, embed, norm_w, lm_head
        self.device, self.dtype = torch.device(device), dtype
        self.cs, self.ce = core_start, core_end
        self.n_core = core_end - core_start
        self.adapter: Optional[LoopAdapter] = None
        self.T = 1
        self.cd_ref = "prev"
        self.cd_rms = True
        self.gdn_mode = "auto"
        self.rys = (0, 0, 0)  # RYS: physical [r0, r1) runs k more times after its first run (the engine's XEN_RYS)
        r = cfg.rot_dim
        self.inv_freq = 1.0 / (cfg.rope_theta ** (torch.arange(0, r, 2, dtype=torch.float32) / r))

    # ---------------------------------------------------------- virtual layout
    def rys_shift(self) -> int:
        r0, r1, k = self.rys
        return k * (r1 - r0)

    def set_rys(self, spec: str):
        """'A-B[xK]' (inclusive physical layers, K extra runs, default 1); '' = off."""
        if not spec:
            self.rys = (0, 0, 0)
            return
        ab, _, k = spec.partition("x")
        a, b = (int(t) for t in ab.split("-"))
        k = int(k) if k else 1
        if not (0 <= a <= b < self.cs and 1 <= k <= 4):
            raise ValueError(f"rys {spec}: A-B[xK], 0 <= A <= B < core_start, K 1..4")
        self.rys = (a, b + 1, k)

    def slot(self, cache: "LoopCache", v: int):
        """The cache slot of the no-RYS virtual layer v (the RYS copies sit right after physical r1 - 1)."""
        return cache.slots[v + self.rys_shift() if v >= self.rys[1] else v]

    def n_virtual(self, T: int) -> int:
        return len(self.layers) + self.n_core * (T - 1) + self.rys_shift()

    def phys_of(self, v: int, T: int) -> int:
        r0, r1, _ = self.rys
        S = self.rys_shift()
        if S:
            if v < r1:
                return v
            if v < r1 + S:
                return r0 + (v - r1) % (r1 - r0)
            v -= S
        if v < self.cs:
            return v
        if v < self.cs + self.n_core * T:
            return self.cs + (v - self.cs) % self.n_core
        return v - self.n_core * (T - 1)

    def set_loop(self, T: int, adapter: Optional[LoopAdapter], cd_ref: str = "prev", cd_rms: bool = True):
        if T > 1 and adapter is None:
            raise ValueError("T>1 needs an adapter (use 'zero' for a no-op adapter)")
        if adapter is not None and adapter.T != T:
            raise ValueError("adapter folded for a different T")
        if T > 1 and self.ce > len(self.layers):
            raise ValueError("core range exceeds the loaded layers")
        self.T, self.adapter = T, (adapter if T > 1 else None)
        self.cd_ref, self.cd_rms = cd_ref, cd_rms

    def new_cache(self) -> LoopCache:
        return LoopCache(self, self.T)

    def rope(self, pos0: int, S: int):
        # text-only M-RoPE: the three position streams are equal, so the interleave is a no-op
        pos = torch.arange(pos0, pos0 + S, dtype=torch.float32)
        freqs = pos[:, None] * self.inv_freq[None, :]
        emb = torch.cat([freqs, freqs], -1)
        return emb.cos().to(self.device, self.dtype), emb.sin().to(self.device, self.dtype)

    # ---------------------------------------------------------- forward
    @torch.no_grad()
    def forward(self, ids: torch.Tensor, cache: LoopCache, rec: Optional[dict] = None,
                rec_layers: bool = False) -> torch.Tensor:
        """ids [B,S] -> logits [B,S,V] fp32. rec (dict) collects stage tensors when given."""
        T, A = self.T, self.adapter
        B, S = ids.shape
        rope = self.rope(cache.pos, S)
        h = self.embed[ids.to(self.embed.device if isinstance(self.embed, torch.Tensor) else "cpu")]
        h = h.to(self.device, self.dtype)
        put = (lambda k, x: rec.setdefault(k, []).append(x.detach().float().cpu())) if rec is not None else (lambda k, x: None)
        putl = put if rec_layers else (lambda k, x: None)
        put("embed", h)
        nL = len(self.layers)
        cs = min(self.cs, nL)
        for v in range(cs):
            h = self.layers[v](h, self.slot(cache, v), rope, None, self.gdn_mode)
            putl(f"v{v}", h)
            if self.rys[2] and v == self.rys[1] - 1:  # the RYS copies: no adapter, their own state
                r0, r1, k = self.rys
                for c in range(k * (r1 - r0)):
                    h = self.layers[r0 + c % (r1 - r0)](h, cache.slots[r1 + c], rope, None, self.gdn_mode)
        anchor = h
        put("anchor", anchor)
        if self.cs >= nL:  # truncated model with no core
            core_out = anchor
            ms = [anchor]
        else:
            ms = []
            x = anchor
            for j in range(min(self.n_core, nL - self.cs)):
                v = self.cs + j
                x = self.layers[self.cs + j](x, self.slot(cache, v), rope, None, self.gdn_mode)
                putl(f"v{v}", x)
            ms.append(x)
            put("m0", x)
            for p in range(1, T):
                m_prev = ms[-1]
                x = A.entry(p, anchor, m_prev)
                put(f"entry{p}", x)
                for j in range(self.n_core):
                    v = self.cs + self.n_core * p + j
                    x = A.mixer(p, j, x, A.mixer_delta(j, m_prev))
                    x = self.layers[self.cs + j](x, self.slot(cache, v), rope, A.layer_lora(v), self.gdn_mode)
                    putl(f"v{v}", x)
                ms.append(x)
                put(f"m{p}", x)
            core_out = ms[-1]
            if T >= 2 and A is not None and A.omega != 0.0:
                ref = ms[0] if self.cd_ref == "first" else ms[-2]
                mf, rf = core_out.float(), ref.float()
                hcd = mf + A.omega * (mf - rf)
                if self.cd_rms:
                    hcd = rms_match(hcd, mf)
                core_out = hcd.to(core_out.dtype)
        put("core_out", core_out)
        h = core_out
        vb = self.cs + self.n_core * T
        for k, pl in enumerate(range(self.ce, nL)):
            v = vb + k
            lora = A.layer_lora(v) if A is not None else None
            h = self.layers[pl](h, self.slot(cache, v), rope, lora, self.gdn_mode)
            putl(f"v{v}", h)
        put("coda_out", h)
        hn = qwen_rmsnorm(h, self.norm_w, self.cfg.eps)
        put("final_norm", hn)
        logits = self.lm_head(hn).float()
        cache.pos += S
        return logits

    @torch.no_grad()
    def generate(self, ids: List[int], max_new: int, eos: Sequence[int] = (), prefill_chunk: int = 0,
                 on_token: Optional[Callable[[int], None]] = None) -> Tuple[List[int], dict]:
        cache = self.new_cache()
        t0 = time.time()
        x = torch.tensor([ids], dtype=torch.long)
        if prefill_chunk and prefill_chunk < len(ids):
            for c in range(0, len(ids), prefill_chunk):
                logits = self.forward(x[:, c:c + prefill_chunk], cache)
        else:
            logits = self.forward(x, cache)
        self._sync()
        t1 = time.time()
        out: List[int] = []
        nxt = int(logits[0, -1].argmax())
        for _ in range(max_new):
            out.append(nxt)
            if on_token:
                on_token(nxt)
            if nxt in eos or len(out) >= max_new:
                break
            logits = self.forward(torch.tensor([[nxt]]), cache)
            nxt = int(logits[0, -1].argmax())
        self._sync()
        t2 = time.time()
        return out, {"prefill_s": t1 - t0, "decode_s": t2 - t1, "prompt_tokens": len(ids), "new_tokens": len(out),
                     "decode_tok_s": (len(out) - 1) / (t2 - t1) if len(out) > 1 and t2 > t1 else 0.0}

    def _sync(self):
        if self.device.type == "xpu":
            torch.xpu.synchronize()


# ============================================================================ loading

PREFIXES = ("model.language_model.", "language_model.model.", "model.")


def load_model(model_dir: str, *, device="cpu", dtype=torch.bfloat16, layers_limit: Optional[int] = None,
               core_start: int = 24, core_end: int = 40, lazy_embed: Optional[bool] = None,
               chunk_cols: int = 8192, verbose: bool = True) -> LoopedModel:
    from safetensors import safe_open
    md = Path(model_dir)
    hf = json.loads((md / "config.json").read_text())
    cfg = TextCfg.from_dict(hf)
    n = cfg.n_layers if layers_limit is None else min(layers_limit, cfg.n_layers)
    idx_path = md / "model.safetensors.index.json"
    if idx_path.is_file():
        wmap = json.loads(idx_path.read_text())["weight_map"]
    else:
        wmap = {}
        for f in sorted(md.glob("*.safetensors")):
            with safe_open(str(f), framework="pt") as fh:
                wmap.update({k: f.name for k in fh.keys()})
    prefix = next((p for p in PREFIXES if f"{p}embed_tokens.weight" in wmap), None)
    if prefix is None:
        raise KeyError("no embed_tokens.weight under known prefixes")
    handles: Dict[str, object] = {}

    def fh(fname):
        if fname not in handles:
            handles[fname] = safe_open(str(md / fname), framework="pt", device="cpu")
        return handles[fname]

    def raw(key) -> Optional[torch.Tensor]:
        if key not in wmap:
            return None
        return fh(wmap[key]).get_tensor(key)

    dev = torch.device(device)
    nbytes = [0]

    def to_dev(t):
        nbytes[0] += t.numel() * t.element_size()
        return t.to(dev)

    dims = cfg.proj_dims()

    def mk_lin(full: str, i_o: Tuple[int, int]) -> Linear:
        w = raw(full + ".weight")
        if w is not None:
            return Linear(i_o[0], i_o[1], dense=to_dev(w), chunk_cols=chunk_cols)
        g = {k: raw(f"{full}.{k}") for k in ("qweight", "qzeros", "scales", "g_idx")}
        if g["qweight"] is None:
            raise KeyError(f"missing {full}")
        return Linear(i_o[0], i_o[1], gptq={k: (to_dev(v) if v is not None else None) for k, v in g.items()},
                      chunk_cols=chunk_cols)

    t0 = time.time()
    layers = []
    for i in range(n):
        lp = f"{prefix}layers.{i}."
        get = lambda k, lp=lp: (lambda t: to_dev(t) if t is not None else None)(raw(lp + k))
        lin = lambda k, lp=lp: mk_lin(lp + k, dims[k])
        layers.append(Layer(cfg, i, get, lin))
        if verbose and (i % 8 == 7 or i == n - 1):
            print(f"[load] layers 0..{i} ({nbytes[0] / 2**30:.2f} GiB on {dev})", file=sys.stderr, flush=True)
    ekey = f"{prefix}embed_tokens.weight"
    if lazy_embed is None:
        lazy_embed = dev.type == "cpu"
    embed = LazyEmbedding(str(md / wmap[ekey]), ekey) if lazy_embed else to_dev(raw(ekey))
    norm_w = to_dev(raw(f"{prefix}norm.weight"))
    lm_head = mk_lin("lm_head", (cfg.hidden, cfg.vocab)) if ("lm_head.weight" in wmap or "lm_head.qweight" in wmap) \
        else Linear(cfg.hidden, cfg.vocab, dense=embed if isinstance(embed, torch.Tensor) else None)
    handles.clear()
    if verbose:
        print(f"[load] done in {time.time() - t0:.1f}s, {nbytes[0] / 2**30:.2f} GiB weights on {dev}, "
              f"layers={n}/{cfg.n_layers} prefix={prefix!r} lazy_embed={lazy_embed}", file=sys.stderr, flush=True)
    return LoopedModel(cfg, layers, embed, norm_w, lm_head, device, dtype, core_start, core_end)


def build_from_state_dict(cfg: TextCfg, sd: Dict[str, torch.Tensor], *, device="cpu", dtype=torch.float32,
                          core_start: int, core_end: int, prefix: str = "model.", quantize: bool = False,
                          chunk_cols: int = 8192) -> LoopedModel:
    """Build from an in-memory HF-style state dict (tests). quantize=True packs linears to GPTQ int4."""
    dims = cfg.proj_dims()
    dev = torch.device(device)

    def mk(full, io):
        w = sd[full + ".weight"]
        if quantize and full.split(".")[-1] not in ("in_proj_a", "in_proj_b"):
            return Linear(io[0], io[1], gptq={k: v.to(dev) for k, v in pack_gptq(w).items()}, chunk_cols=chunk_cols)
        return Linear(io[0], io[1], dense=w.to(dev), chunk_cols=chunk_cols)

    layers = []
    for i in range(cfg.n_layers):
        lp = f"{prefix}layers.{i}."
        layers.append(Layer(cfg, i, lambda k, lp=lp: sd[lp + k].to(dev) if (lp + k) in sd else None,
                            lambda k, lp=lp: mk(lp + k, dims[k])))
    embed = sd[f"{prefix}embed_tokens.weight"].to(dev)
    lm = mk("lm_head", (cfg.hidden, cfg.vocab)) if "lm_head.weight" in sd else Linear(cfg.hidden, cfg.vocab, dense=embed)
    return LoopedModel(cfg, layers, embed, sd[f"{prefix}norm.weight"].to(dev), lm, device, dtype, core_start, core_end)


# ============================================================================ tokenizer / prompts

class Tok:
    def __init__(self, model_dir: str):
        self.dir = model_dir
        self.hf = None
        try:
            from transformers import AutoTokenizer
            self.hf = AutoTokenizer.from_pretrained(model_dir)
        except Exception:
            from tokenizers import Tokenizer
            self.tk = Tokenizer.from_file(str(Path(model_dir) / "tokenizer.json"))

    def encode(self, text: str, chat: bool = False, think: bool = True) -> List[int]:
        if chat:
            if self.hf is None:
                raise RuntimeError("--chat needs transformers")
            text = self.hf.apply_chat_template([{"role": "user", "content": text}], tokenize=False,
                                               add_generation_prompt=True, enable_thinking=think)
        if self.hf is not None:
            return self.hf.encode(text, add_special_tokens=False)
        return self.tk.encode(text, add_special_tokens=False).ids

    def decode(self, ids: List[int]) -> str:
        return self.hf.decode(ids) if self.hf is not None else self.tk.decode(ids)


def eos_ids(model_dir: str) -> List[int]:
    p = Path(model_dir) / "generation_config.json"
    if p.is_file():
        e = json.loads(p.read_text()).get("eos_token_id", [])
        return list(e) if isinstance(e, list) else [int(e)]
    return []


# ============================================================================ dump

def run_dump(model: LoopedModel, ids: List[int], out_dir: str, *, mode: str, topk: int, layers: bool, meta: dict):
    from safetensors.torch import save_file
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    modes = ["prefill", "decode"] if mode == "both" else [mode]
    x = torch.tensor([ids], dtype=torch.long)
    for m in modes:
        cache = model.new_cache()
        rec: dict = {}
        t0 = time.time()
        if m == "prefill":
            logits = model.forward(x, cache, rec, rec_layers=layers)
        else:
            parts = [model.forward(x[:, i:i + 1], cache, rec, rec_layers=layers) for i in range(len(ids))]
            logits = torch.cat(parts, 1)
        dt = time.time() - t0
        t = {k: torch.cat(v, 1)[0].contiguous() for k, v in rec.items()}  # [S, H] fp32
        lv, li = logits[0].topk(topk, -1)
        t["logits_topk_val"], t["logits_topk_idx"] = lv.contiguous(), li.to(torch.int64).contiguous()
        t["ids"] = torch.tensor(ids, dtype=torch.int64)
        stage = {k: v for k, v in t.items() if not re.fullmatch(r"v\d+", k)}
        save_file(stage, str(out / f"stages_{m}.safetensors"))
        if layers:
            save_file({k: v for k, v in t.items() if re.fullmatch(r"v\d+", k)}, str(out / f"layers_{m}.safetensors"))
        print(f"[dump] {m}: {len(ids)} tokens in {dt:.1f}s -> {out}/stages_{m}.safetensors "
              f"keys={sorted(stage)}", file=sys.stderr)
        meta[f"{m}_seconds"] = dt
        meta[f"{m}_argmax"] = li[:, 0].tolist()
    meta.update({"ids": ids, "T": model.T, "n_virtual_layers": model.n_virtual(model.T),
                 "core_start": model.cs, "core_end": model.ce, "dtype": str(model.dtype),
                 "note": "stage tensors are [S,H] fp32 copies of the activation-dtype residual stream; "
                         "vN = residual after virtual layer N; mP = core output of pass P; "
                         "core_out = after LoopCD; coda_out = pre final norm; final_norm = lm_head input"})
    (out / "meta.json").write_text(json.dumps(meta, indent=1) + "\n", newline="\n")


# ============================================================================ tasks (quality / wall time)

def run_tasks(model: LoopedModel, tok: Tok, tasks_file: str, T_list: List[int], adapter_args: dict,
              out_path: str, max_new: int, chat: bool, think: bool, eos: List[int]):
    tasks = [json.loads(l) for l in Path(tasks_file).read_text(encoding="utf-8").splitlines() if l.strip()]
    res = []
    with open(out_path, "w", encoding="utf-8", newline="\n") as fo:
        for T in T_list:
            ad = load_adapter(T=T, **adapter_args)
            model.set_loop(T, ad, adapter_args["cd_ref"], adapter_args["cd_rms"])
            for t in tasks:
                ids = tok.encode(t["prompt"], chat=chat, think=think)
                gen, st = model.generate(ids, t.get("max_new", max_new), eos)
                text = tok.decode(gen)
                ans = t.get("answer")
                ok = None
                if ans is not None:
                    tail = text.split("</think>")[-1]
                    ok = bool(re.search(ans, tail)) if t.get("regex") else (str(ans) in tail)
                r = {"T": T, "id": t.get("id"), "ok": ok, **st, "text": text}
                res.append(r)
                fo.write(json.dumps(r, ensure_ascii=False) + "\n")
                fo.flush()
                print(f"[task] T={T} {t.get('id')}: ok={ok} new={st['new_tokens']} "
                      f"prefill={st['prefill_s']:.1f}s decode={st['decode_tok_s']:.2f} tok/s", file=sys.stderr)
            del ad
    for T in T_list:
        rs = [r for r in res if r["T"] == T]
        okn = sum(1 for r in rs if r["ok"])
        wall = sum(r["prefill_s"] + r["decode_s"] for r in rs)
        print(f"T={T}: {okn}/{len(rs)} correct, wall {wall:.0f}s, "
              f"mean decode {sum(r['decode_tok_s'] for r in rs) / max(1, len(rs)):.2f} tok/s")


# ============================================================================ CLI

def main():
    ap = argparse.ArgumentParser(description="Looped-Qwen3.8-27B torch reference")
    ap.add_argument("--model", required=True, help="base checkpoint dir (GPTQ or dense Qwen3.5)")
    ap.add_argument("--adapter", default="none",
                    help="released .safetensors | folded dir (adapter_fold.py) | zero | random[:seed] | none")
    ap.add_argument("--T", type=int, default=2)
    ap.add_argument("--rys", default="", help="RYS repeat A-B[xK] (the engine's XEN_RYS), e.g. 16-19")
    ap.add_argument("--T-list", default="1,2,3", help="--tasks: comma list of T to compare")
    ap.add_argument("--prompt")
    ap.add_argument("--prompt-file")
    ap.add_argument("--chat", action="store_true", help="wrap the prompt in the chat template")
    ap.add_argument("--no-think", action="store_true", help="chat template with enable_thinking=False")
    ap.add_argument("--max-new", type=int, default=64)
    ap.add_argument("--prefill-chunk", type=int, default=0)
    ap.add_argument("--device", default="cpu", choices=["cpu", "xpu"])
    ap.add_argument("--dtype", default="bf16", choices=list(DTYPES))
    ap.add_argument("--layers-limit", type=int, default=None, help="load only layers [0,N) (CPU smoke tests)")
    ap.add_argument("--core-start", type=int, default=None, help="default: adapter json or 24")
    ap.add_argument("--core-end", type=int, default=None, help="default: adapter json or 40")
    ap.add_argument("--coda-lora-layers", type=int, default=None)
    ap.add_argument("--loop-cd-omega", type=float, default=None, help="default 0.15 if T>=3 else 0")
    ap.add_argument("--loop-cd-ref", default="prev", choices=["prev", "first"])
    ap.add_argument("--no-loop-cd-rms-match", action="store_true")
    ap.add_argument("--gdn-mode", default="auto", choices=["auto", "chunk", "recurrent"])
    ap.add_argument("--chunk-cols", type=int, default=8192, help="GPTQ dequant column chunk")
    ap.add_argument("--lazy-embed", default=None, choices=[None, "0", "1"])
    ap.add_argument("--dump", help="dump per-stage hidden states to DIR (no generation)")
    ap.add_argument("--dump-tokens", type=int, default=32)
    ap.add_argument("--dump-mode", default="both", choices=["prefill", "decode", "both"])
    ap.add_argument("--dump-layers", action="store_true", help="also dump the residual after every virtual layer")
    ap.add_argument("--dump-topk", type=int, default=20)
    ap.add_argument("--tasks", help="jsonl of {id,prompt,answer[,regex,max_new]} -> quality/wall-time table")
    ap.add_argument("--out", default="loop_tasks.jsonl")
    a = ap.parse_args()

    if a.device == "xpu" and not (hasattr(torch, "xpu") and torch.xpu.is_available()):
        sys.exit("xpu requested but torch.xpu is not available")
    cs, ce = a.core_start, a.core_end
    if (cs is None or ce is None) and a.adapter not in ("none", "zero") and not a.adapter.startswith("random"):
        if Path(a.adapter).is_dir():
            lc = json.loads((Path(a.adapter) / "loop_config.json").read_text())
        else:
            lc = AF.loop_cfg_from_meta(AF.read_meta(a.adapter))
        cs = lc["core_start"] if cs is None else cs
        ce = lc["core_end"] if ce is None else ce
    cs = 24 if cs is None else cs
    ce = 40 if ce is None else ce
    dtype = DTYPES[a.dtype]
    lazy = None if a.lazy_embed is None else a.lazy_embed == "1"
    model = load_model(a.model, device=a.device, dtype=dtype, layers_limit=a.layers_limit, core_start=cs,
                       core_end=ce, lazy_embed=lazy, chunk_cols=a.chunk_cols)
    model.gdn_mode = a.gdn_mode
    model.set_rys(a.rys)
    adapter_args = dict(spec=a.adapter, model_cfg=model.cfg, core_start=cs, core_end=ce,
                        coda_lora_layers=a.coda_lora_layers, omega=a.loop_cd_omega, cd_ref=a.loop_cd_ref,
                        cd_rms=not a.no_loop_cd_rms_match, device=model.device, act_dtype=dtype)
    tok = Tok(a.model)
    eos = eos_ids(a.model)
    if a.tasks:
        run_tasks(model, tok, a.tasks, [int(x) for x in a.T_list.split(",")], adapter_args, a.out, a.max_new,
                  a.chat, not a.no_think, eos)
        return
    ad = load_adapter(T=a.T, **adapter_args)
    model.set_loop(a.T, ad, a.loop_cd_ref, not a.no_loop_cd_rms_match)
    if ad is not None:
        print(f"[adapter] T={a.T} omega={ad.omega} slots={ad.cfg.get('slots')} t_max={ad.cfg.get('t_max')} "
              f"lora_layers={len(ad.lora)}", file=sys.stderr)
    text = a.prompt if a.prompt is not None else (Path(a.prompt_file).read_text(encoding="utf-8") if a.prompt_file else None)
    if text is None:
        sys.exit("--prompt or --prompt-file required")
    ids = tok.encode(text, chat=a.chat, think=not a.no_think)
    if a.dump:
        ids = ids[: a.dump_tokens]
        run_dump(model, ids, a.dump, mode=a.dump_mode, topk=a.dump_topk, layers=a.dump_layers,
                 meta={"model": str(a.model), "adapter": a.adapter, "prompt_tokens": len(ids),
                       "layers_limit": a.layers_limit, "gdn_mode": a.gdn_mode})
        return
    print(f"[gen] prompt {len(ids)} tokens, T={a.T}", file=sys.stderr)
    out, st = model.generate(ids, a.max_new, eos, a.prefill_chunk)
    print(tok.decode(out))
    print(json.dumps({"ids": out, **st}), file=sys.stderr)


if __name__ == "__main__":
    main()
