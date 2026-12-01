#!/usr/bin/env python3
"""CPU-only self-test of looped_ref.py / adapter_fold.py on a tiny random model.

Tiny model: 12 layers = 2 prelude (GDN, GDN) + core 2..9 (2x [GDN,GDN,GDN,ATTN]) + 2 coda
(GDN, ATTN); H=128 so every linear can also be GPTQ-packed with group 128.

Checks
  1. T=1 == plain sequential model, bit-exact (prefill + decode), even with an adapter loaded.
  2. Zero adapter (all gates 0, lora_b 0, so gs=tanh(0)=0, gm=0, g=0, dk=0): the entry returns
     bf16(anchor) == anchor, each mixer returns x, every LoRA delta is 0, so pass p>=1 re-runs the
     stock core on the anchor with its own fresh cache: m_p == m_0 exactly, LoopCD is a no-op
     (m - ref = 0, rms_match scale = 1), so the looped model == the plain model bit-exactly at
     T=2 and T=3 (omega 0.15), for prefill and decode, in bf16 and fp32.
  3. Fold round-trip: raw -> fold -> write dir -> read dir gives identical tensors; forward with the
     dir == forward with the raw file (bit-exact); both match an independent unfolded
     implementation (MLX-style dynamic gates, gate on h, x + dk*x mixer) within fp32 rounding.
  4. Per-pass caches: full prefill == chunked prefill + token-by-token decode (T=2, T=3, random
     adapter), within chunk-vs-recurrent GDN rounding.
  5. GPTQ v1 pack/unpack round trip; quantized model == dense model on the dequantized weights.
  6. Slot clamp: T=6 with T_max=4 clamps pi/ri to 2; without T_max to 6.
  7. Released-schema shape check: a synthetic adapter with the 27B dims has 682 tensors and
     62,853,632 params (spec §5); folded T=2 has 336 LoRA tensors and the documented loop keys.
  8. (if transformers has qwen3_5) plain model == transformers Qwen3_5ForCausalLM (fp32, eager).

Run:  ONEAPI_DEVICE_SELECTOR=opencl:cpu python test_ref_small.py   (or pytest -q test_ref_small.py)
"""
from __future__ import annotations

import math
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("ONEAPI_DEVICE_SELECTOR", "opencl:cpu")
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "")

import torch
import torch.nn.functional as F

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adapter_fold as AF  # noqa: E402
import looped_ref as R  # noqa: E402

torch.manual_seed(0)
torch.set_num_threads(min(8, os.cpu_count() or 1))

LT = ["linear_attention"] * 2 + (["linear_attention"] * 3 + ["full_attention"]) * 2 + ["linear_attention", "full_attention"]
CS, CE = 2, 10
HF_CFG = {
    "hidden_size": 128, "intermediate_size": 256, "num_hidden_layers": len(LT), "layer_types": LT,
    "num_attention_heads": 2, "num_key_value_heads": 1, "head_dim": 64, "linear_num_key_heads": 2,
    "linear_key_head_dim": 32, "linear_num_value_heads": 4, "linear_value_head_dim": 32,
    "linear_conv_kernel_dim": 4, "vocab_size": 104, "rms_norm_eps": 1e-6, "attn_output_gate": True,
    "rope_parameters": {"rope_type": "default", "rope_theta": 1e7, "partial_rotary_factor": 0.25,
                        "mrope_section": [3, 3, 2], "mrope_interleaved": True},
}
CFG = R.TextCfg.from_dict(HF_CFG)
NCODA = 2


def make_sd(seed=0):
    g = torch.Generator().manual_seed(seed)
    rn = lambda *s, std=0.08: torch.randn(*s, generator=g) * std
    sd = {"model.embed_tokens.weight": rn(CFG.vocab, CFG.hidden, std=1.0),
          "model.norm.weight": rn(CFG.hidden, std=0.1), "lm_head.weight": rn(CFG.vocab, CFG.hidden)}
    dims = CFG.proj_dims()
    for i, kind in enumerate(LT):
        p = f"model.layers.{i}."
        sd[p + "input_layernorm.weight"] = rn(CFG.hidden, std=0.1)
        sd[p + "post_attention_layernorm.weight"] = rn(CFG.hidden, std=0.1)
        for m in ("mlp.gate_proj", "mlp.up_proj", "mlp.down_proj"):
            i_, o_ = dims[m]
            sd[p + m + ".weight"] = rn(o_, i_)
        if kind == "linear_attention":
            for m in ("linear_attn.in_proj_qkv", "linear_attn.in_proj_z", "linear_attn.in_proj_a",
                      "linear_attn.in_proj_b", "linear_attn.out_proj"):
                i_, o_ = dims[m]
                sd[p + m + ".weight"] = rn(o_, i_)
            C = 2 * CFG.lin_nk * CFG.lin_dk + CFG.lin_nv * CFG.lin_dv
            sd[p + "linear_attn.conv1d.weight"] = rn(C, 1, CFG.conv_k, std=0.3)
            sd[p + "linear_attn.A_log"] = torch.log(torch.rand(CFG.lin_nv, generator=g) * 15 + 1)
            sd[p + "linear_attn.dt_bias"] = rn(CFG.lin_nv, std=1.0)
            sd[p + "linear_attn.norm.weight"] = 1 + rn(CFG.lin_dv, std=0.1)
        else:
            for m in ("self_attn.q_proj", "self_attn.k_proj", "self_attn.v_proj", "self_attn.o_proj"):
                i_, o_ = dims[m]
                sd[p + m + ".weight"] = rn(o_, i_)
            sd[p + "self_attn.q_norm.weight"] = rn(CFG.head_dim, std=0.1)
            sd[p + "self_attn.k_norm.weight"] = rn(CFG.head_dim, std=0.1)
    return sd


SD = make_sd()


def build(dtype, quantize=False):
    sd = {k: v.to(dtype) if v.is_floating_point() and not quantize else v for k, v in SD.items()}
    return R.build_from_state_dict(CFG, sd, dtype=dtype, core_start=CS, core_end=CE, quantize=quantize)


def raw_adapter(mode, seed=1):
    return AF.make_raw_adapter(hidden=CFG.hidden, layer_kinds_core=LT[CS:CE], layer_kinds_coda=LT[CE:CE + NCODA],
                               proj_dims=CFG.proj_dims(), mode=mode, seed=seed, entry_rank=32, mixer_rank=32)


META = {"loop_config": {"core_start": CS, "core_end": CE, "coda_lora_layers": NCODA, "lora_alpha": 32.0}, "T_max": 4}


def adapter_from_raw(raw, T, dtype, omega=None, meta=META):
    lora, loop, cfg = AF.fold(raw, meta, T, loop_cd_omega=omega)
    return R.LoopAdapter(lora, loop, cfg, "cpu", dtype)


def plain_forward(model, ids, caches=None, pos=0):
    """Independent sequential model: embed -> all layers -> norm -> lm_head."""
    if caches is None:
        caches = [R.GDNState() if k == "linear_attention" else R.KVState() for k in LT]
    h = model.embed[ids].to(model.dtype)
    rope = model.rope(pos, ids.shape[1])
    for i, L in enumerate(model.layers):
        h = L(h, caches[i], rope)
    return model.lm_head(R.qwen_rmsnorm(h, model.norm_w, CFG.eps)).float(), caches


def run(model, ids, T, adapter, split=None, rec=None):
    model.set_loop(T, adapter)
    cache = model.new_cache()
    if split is None:
        return model.forward(ids, cache, rec)
    outs = [model.forward(ids[:, :split], cache, rec)]
    for i in range(split, ids.shape[1]):
        outs.append(model.forward(ids[:, i:i + 1], cache, rec))
    return torch.cat(outs, 1)


def plain_split(model, ids, split):
    lo, c = plain_forward(model, ids[:, :split])
    outs = [lo]
    for i in range(split, ids.shape[1]):
        lo, c = plain_forward(model, ids[:, i:i + 1], c, pos=i)
        outs.append(lo)
    return torch.cat(outs, 1)


IDS = torch.randint(0, CFG.vocab, (1, 70), generator=torch.Generator().manual_seed(5))  # > one GDN chunk


# --------------------------------------------------------------------------- tests

def test_t1_equals_plain():
    for dt in (torch.bfloat16, torch.float32):
        m = build(dt)
        ref = plain_forward(m, IDS)[0]
        ad = adapter_from_raw(raw_adapter("random"), 2, dt)
        m.adapter = ad  # must be ignored at T=1
        got = run(m, IDS, 1, None)
        assert torch.equal(got, ref), f"T=1 prefill != plain ({dt})"
        got = run(m, IDS, 1, None, split=40)
        assert torch.equal(got, plain_split(m, IDS, 40)), f"T=1 decode != plain ({dt})"


def test_zero_adapter_equals_plain():
    for dt in (torch.bfloat16, torch.float32):
        m = build(dt)
        ref = plain_forward(m, IDS)[0]
        ref_split = plain_split(m, IDS, 40)
        for T in (2, 3):
            ad = adapter_from_raw(raw_adapter("zero"), T, dt)
            assert ad.omega == (0.15 if T >= 3 else 0.0)
            rec = {}
            got = run(m, IDS, T, ad, rec=rec)
            assert torch.equal(got, ref), f"zero adapter T={T} prefill != plain ({dt})"
            for p in range(1, T):
                assert torch.equal(rec[f"m{p}"][0], rec["m0"][0]), f"m{p} != m0"
            assert torch.equal(rec["core_out"][0], rec["m0"][0])
            got = run(m, IDS, T, ad, split=40)
            assert torch.equal(got, ref_split), f"zero adapter T={T} decode != plain ({dt})"


class Unfolded:
    """Independent dynamic-gate implementation straight from the raw tensors (MLX-style)."""

    def __init__(self, raw, T, dtype, t_max=4, alpha=32.0, omega=None):
        self.raw, self.T, self.dtype = {k: v.float() for k, v in raw.items()}, T, dtype
        self.ms = (t_max - 2) if t_max is not None and t_max >= 2 else None
        self.alpha = alpha
        self.omega = (0.15 if T >= 3 else 0.0) if omega is None else omega
        self.n_core = CE - CS

    def slot(self, i):
        cap = 6 if self.ms is None else min(6, self.ms)
        return max(0, min(i, cap))

    def pr(self, p):
        return self.slot(p - 1), self.slot(self.T - 1 - p)

    def entry(self, p, anchor, m_prev):
        r = self.raw
        pi, ri = self.pr(p)
        w = "workspace_entry."
        af, sf = anchor.float(), m_prev.float()
        ns = sf * torch.rsqrt((sf * sf).mean(-1, keepdim=True) + 1e-5) * r[w + "norm_s.weight"]
        na = af * torch.rsqrt((af * af).mean(-1, keepdim=True) + 1e-5) * r[w + "norm_a.weight"]
        s_hat = ns * torch.sqrt((af * af).mean(-1, keepdim=True) + 1e-6) / torch.sqrt((ns * ns).mean(-1, keepdim=True) + 1e-6)
        delta = torch.cat([ns, na], -1) @ r[w + "entry_a"].t() @ r[w + "entry_b"].t()
        gs = torch.tanh(r[w + "g_state_base"] + r[w + "g_state_pass"][pi] + r[w + "g_state_rem"][ri])
        gm = r[w + "g_mix_base"] + r[w + "g_mix_pass"][pi] + r[w + "g_mix_rem"][ri]
        return (af + gs * (s_hat - af) + gm * delta).to(anchor.dtype)

    def mixer_delta(self, j, m_prev):
        r = self.raw
        x = m_prev.float()
        u = x * torch.rsqrt((x * x).mean(-1, keepdim=True) + 1e-5) * r[f"core_steps.{j}.mixer.norm.weight"]
        return u @ r[f"core_steps.{j}.mixer.mix_a"].t() @ r[f"core_steps.{j}.mixer.mix_b"].t()

    def mixer(self, p, j, x, delta):
        r, pi, ri = self.raw, *self.pr(p)
        q = f"core_steps.{j}.mixer."
        g = r[q + "gamma"] + r[q + "gamma_pass"][pi] + r[q + "gamma_rem"][ri]
        dk = r[q + "delta_kappa"] + r[q + "dkappa_pass"][pi] + r[q + "dkappa_rem"][ri]
        xf = x.float()
        return (xf + dk * xf + g * delta).to(x.dtype)

    def layer_lora(self, v):
        nc = self.n_core
        if CS + nc <= v < CS + nc * self.T:
            p, j = divmod(v - CS, nc)
            pfx, (pi, ri) = f"core_steps.{j}.layer.", self.pr(p)
        elif CS + nc * self.T <= v < CS + nc * self.T + NCODA:
            pfx, pi = f"coda.{v - CS - nc * self.T}.", None
        else:
            return None
        out = {}
        for proj in AF.ALL_PROJS:
            ka = pfx + proj + ".lora_a"
            if ka not in self.raw:
                continue
            A, Bm = self.raw[ka], self.raw[pfx + proj + ".lora_b"]
            scale = self.alpha / A.shape[0]
            gate = torch.ones(A.shape[0])
            if pi is not None:
                gate = gate + self.raw[pfx + proj + ".pass_delta"][pi] + self.raw[pfx + proj + ".rem_delta"][ri]

            def f(x, A=A, Bm=Bm, gate=gate, scale=scale):
                h = x @ A.t().to(x.dtype)
                h = h * gate.to(x.dtype)
                return h @ (Bm * scale).t().to(x.dtype)
            out[proj] = f
        return out


def test_fold_roundtrip_and_unfolded():
    raw = raw_adapter("random", seed=3)
    for T in (2, 3):
        lora, loop, cfg = AF.fold(raw, META, T)
        with tempfile.TemporaryDirectory() as d:
            AF.write_dir(d, lora, loop, cfg)
            l2, p2, c2 = AF.read_dir(d)
        assert set(l2) == set(lora) and all(torch.equal(l2[k], lora[k]) for k in lora)
        assert set(p2) == set(loop) and all(torch.equal(p2[k], loop[k]) for k in loop)
        assert c2["T"] == T and c2["slots"] == cfg["slots"]
        for dt in (torch.float32, torch.bfloat16):
            m = build(dt)
            a1 = R.LoopAdapter(lora, loop, cfg, "cpu", dt)
            a2 = R.LoopAdapter(l2, p2, c2, "cpu", dt)
            y1, y2 = run(m, IDS, T, a1), run(m, IDS, T, a2)
            assert torch.equal(y1, y2), "folded dir forward != raw-fold forward"
            if dt == torch.float32:
                u = Unfolded(raw, T, dt)
                m.T, m.adapter = T, u
                yu = m.forward(IDS, R.LoopCache(m, T))
                err = (y1 - yu).abs().max().item() / y1.abs().max().item()
                assert err < 1e-4, f"folded vs unfolded rel err {err:.2e} (T={T})"
                plain = plain_forward(m, IDS)[0]
                assert (y1 - plain).abs().max().item() > 1e-2, "random adapter had no effect"


def test_cache_consistency():
    raw = raw_adapter("random", seed=4)
    m = build(torch.float32)
    for T in (2, 3):
        ad = adapter_from_raw(raw, T, torch.float32)
        full = run(m, IDS, T, ad)
        split = run(m, IDS, T, ad, split=33)
        err = (full - split).abs().max().item() / full.abs().max().item()
        assert err < 1e-4, f"prefill vs prefill+decode rel err {err:.2e} (T={T})"
        # sharing one cache slot across passes would break this; make sure the slots are distinct
        c = m.new_cache()
        assert len(c.slots) == len(LT) + (CE - CS) * (T - 1)


def test_gptq():
    w = torch.randn(256, 384) * 0.05
    pk = R.pack_gptq(w)
    lin = R.Linear(384, 256, gptq=pk, chunk_cols=64)
    deq = lin.dense_weight()
    # RTN reference
    wg = w.t().reshape(3, 128, 256)
    s = (wg.abs().amax(1) / 7).half().float()
    ref = ((torch.clamp(torch.round(wg / s[:, None]) + 8, 0, 15) - 8) * s[:, None]).reshape(384, 256).t()
    assert torch.equal(deq, ref), "GPTQ unpack != RTN reference"
    assert set(R.unpack_int4_cols(pk["qzeros"]).unique().tolist()) == {7}
    x = torch.randn(3, 384)
    assert torch.allclose(lin(x), x @ deq.t(), atol=1e-5)
    mq = build(torch.float32, quantize=True)
    # dense model on the dequantized weights
    sd = dict(SD)
    for i, L in enumerate(mq.layers):
        for name in dir(L):
            obj = getattr(L, name)
            if isinstance(obj, R.Linear) and obj.qweight is not None:
                mod = {"q_proj": "self_attn.", "k_proj": "self_attn.", "v_proj": "self_attn.", "o_proj": "self_attn.",
                       "gate_proj": "mlp.", "up_proj": "mlp.", "down_proj": "mlp."}.get(name, "linear_attn.")
                sd[f"model.layers.{i}.{mod}{name}.weight"] = obj.dense_weight()
    sd["lm_head.weight"] = mq.lm_head.dense_weight()
    md = R.build_from_state_dict(CFG, sd, dtype=torch.float32, core_start=CS, core_end=CE)
    ad = adapter_from_raw(raw_adapter("random", seed=6), 2, torch.float32)
    yq, yd = run(mq, IDS, 2, ad), run(md, IDS, 2, ad)
    err = (yq - yd).abs().max().item() / yd.abs().max().item()
    assert err < 1e-5, f"GPTQ model vs dequantized dense rel err {err:.2e}"


def test_slot_clamp():
    raw = raw_adapter("random", seed=7)
    _, _, c = AF.fold(raw, META, 6)
    assert c["slots"] == [[1, 0, 2], [2, 1, 2], [3, 2, 2], [4, 2, 1], [5, 2, 0]], c["slots"]
    meta = {"loop_config": META["loop_config"]}  # v3: no T_max -> cap 6
    _, _, c = AF.fold(raw, meta, 9)
    assert c["slots"][0] == [1, 0, 6] and c["slots"][-1] == [8, 6, 0], c["slots"]
    _, _, c = AF.fold(raw, META, 3)
    assert c["slots"] == [[1, 0, 1], [2, 1, 0]]


def test_released_schema_shapes():
    cfg27 = R.TextCfg.from_dict({
        "hidden_size": 5120, "intermediate_size": 17408, "num_hidden_layers": 64, "full_attention_interval": 4,
        "num_attention_heads": 24, "num_key_value_heads": 4, "head_dim": 256, "linear_num_key_heads": 16,
        "linear_key_head_dim": 128, "linear_num_value_heads": 48, "linear_value_head_dim": 128,
        "linear_conv_kernel_dim": 4, "vocab_size": 248320,
        "rope_parameters": {"rope_theta": 1e7, "partial_rotary_factor": 0.25}})
    raw = AF.make_raw_adapter(hidden=5120, layer_kinds_core=cfg27.layer_types[24:40],
                              layer_kinds_coda=cfg27.layer_types[40:52], proj_dims=cfg27.proj_dims(), mode="zero")
    assert len(raw) == 682, len(raw)
    assert sum(v.numel() for v in raw.values()) == 62_853_632, sum(v.numel() for v in raw.values())
    assert tuple(raw["workspace_entry.entry_a"].shape) == (128, 10240)
    assert tuple(raw["core_steps.3.layer.self_attn.q_proj.lora_b"].shape) == (12288, 16)
    assert tuple(raw["coda.0.linear_attn.in_proj_qkv.lora_b"].shape) == (10240, 16)
    lora, loop, c = AF.fold(raw, {"loop_config": {}, "T_max": 4}, 2)
    assert len(lora) == 2 * (96 + 72), len(lora)
    vs = sorted({int(k[len(AF.PEFT_PREFIX):].split(".")[0]) for k in lora})
    assert vs == list(range(40, 56)) + list(range(56, 68)), vs
    assert AF.peft_key(43, "self_attn.q_proj", "B") in lora
    assert "loop.p1.core15.one_plus_dk" in loop and "loop.p1.entry.gs" in loop and "loop.core0.mixer.mix_a" in loop
    assert len(loop) == 4 + 3 * 16 + 2 + 2 * 16
    assert c["slots"] == [[1, 0, 0]] and c["loop_cd_omega"] == 0.0
    assert torch.equal(loop["loop.p1.entry.gs"], torch.zeros(5120))
    assert torch.equal(loop["loop.p1.core0.one_plus_dk"], torch.ones(5120))


def test_hf_parity():
    try:
        from transformers.models.qwen3_5.configuration_qwen3_5 import Qwen3_5TextConfig
        from transformers.models.qwen3_5.modeling_qwen3_5 import Qwen3_5ForCausalLM
    except Exception as e:  # pragma: no cover
        print(f"  (skipped: {e})")
        return
    hc = Qwen3_5TextConfig(**{k: v for k, v in HF_CFG.items()}, tie_word_embeddings=False)
    hc._attn_implementation = "eager"
    hm = Qwen3_5ForCausalLM(hc).eval().float()
    missing, unexpected = hm.load_state_dict({k: v.float() for k, v in SD.items()}, strict=False)
    assert not unexpected, unexpected
    assert not [k for k in missing if "inv_freq" not in k], missing
    with torch.no_grad():
        ref = hm(input_ids=IDS, use_cache=False).logits.float()
    m = build(torch.float32)
    got = run(m, IDS, 1, None)
    err = (got - ref).abs().max().item() / ref.abs().max().item()
    assert err < 1e-4, f"vs transformers rel err {err:.2e}"
    print(f"  transformers {__import__('transformers').__version__}: rel err {err:.2e}")


def dup_forward(model, ids, order, caches=None, pos=0):
    """Independent sequential model over a physical layer order (RYS = some layers listed twice, own state each)."""
    if caches is None:
        caches = [R.GDNState() if LT[i] == "linear_attention" else R.KVState() for i in order]
    h = model.embed[ids].to(model.dtype)
    rope = model.rope(pos, ids.shape[1])
    for c, i in zip(caches, order):
        h = model.layers[i](h, c, rope)
    return model.lm_head(R.qwen_rmsnorm(h, model.norm_w, CFG.eps)).float(), caches


def test_rys():
    order = [0, 1, 0, 1] + list(range(2, len(LT)))  # RYS 0-1 x1
    for dt in (torch.bfloat16, torch.float32):
        m = build(dt)
        m.set_rys("0-1")
        assert m.n_virtual(1) == len(LT) + 2 and [m.phys_of(v, 1) for v in range(m.n_virtual(1))] == order
        assert [m.phys_of(v, 2) for v in range(m.n_virtual(2))] == order[:4 + CS - 2] + list(range(CS, CE)) * 2 + list(range(CE, len(LT)))
        ref = dup_forward(m, IDS, order)[0]
        assert torch.equal(run(m, IDS, 1, None), ref), f"RYS T=1 prefill != duplicated plain ({dt})"
        lo, c = dup_forward(m, IDS[:, :40], order)
        outs = [lo]
        for i in range(40, IDS.shape[1]):
            lo, c = dup_forward(m, IDS[:, i:i + 1], order, c, pos=i)
            outs.append(lo)
        assert torch.equal(run(m, IDS, 1, None, split=40), torch.cat(outs, 1)), f"RYS T=1 decode != duplicated plain ({dt})"
        for T in (2, 3):  # a zero adapter adds nothing: RYS + zero loop == the duplicated plain model
            ad = adapter_from_raw(raw_adapter("zero"), T, dt)
            assert torch.equal(run(m, IDS, T, ad), ref), f"RYS + zero adapter T={T} != duplicated plain ({dt})"
        ad = adapter_from_raw(raw_adapter("random"), 2, dt)
        full, split = run(m, IDS, 2, ad), run(m, IDS, 2, ad, split=40)
        err = ((full - split).abs().max() / full.abs().max()).item()
        assert dt == torch.bfloat16 or err < 1e-4, f"RYS T=2 prefill vs decode rel err {err:.2e} ({dt})"  # as test_cache_consistency: fp32
        m.set_rys("")
        assert not torch.equal(run(m, IDS, 2, ad), full), "RYS had no effect"


TESTS = [test_t1_equals_plain, test_zero_adapter_equals_plain, test_fold_roundtrip_and_unfolded,
         test_cache_consistency, test_gptq, test_slot_clamp, test_released_schema_shapes, test_hf_parity, test_rys]

if __name__ == "__main__":
    bad = 0
    for t in TESTS:
        try:
            t()
            print(f"PASS {t.__name__}")
        except Exception as e:
            bad += 1
            import traceback
            traceback.print_exc()
            print(f"FAIL {t.__name__}: {e}")
    print("ALL PASS" if not bad else f"{bad} FAILED")
    sys.exit(1 if bad else 0)
