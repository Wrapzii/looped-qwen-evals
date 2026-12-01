#!/usr/bin/env python3
"""Fold the released Looped-Qwen3.8-27B adapter into a per-T directory for the engine.

Input: the released adapter (`v3.1/ckpt_200.safetensors`, 682 F32 tensors, MLX
`trainable_parameters()` names) plus its `.json` sidecar (`loop_config`, `T_max`).

Output: a DIRECTORY for one fixed T (number of core passes). Gates depend on T
through rem_idx = T-1-p, so a folded dir is only valid for the T it was made for.

Virtual layer numbering (V = 48 + 16*T for the 27B):
    v = 0..cs-1                      prelude layer v            (phys v)
    v = cs + n_core*p + j            pass p (0..T-1), core j    (phys cs+j)
    v = cs + n_core*T + k            coda layer k               (phys ce+k)
with cs=core_start=24, ce=core_end=40, n_core=ce-cs=16. Pass 0 and the prelude
carry no LoRA. Every virtual layer owns its own KV / GDN state slot.

Files written into OUT_DIR:

1. adapter_model.safetensors  (all F32, PEFT naming)
     base_model.model.model.language_model.layers.{v}.{module}.lora_A.weight  [r, in]
     base_model.model.model.language_model.layers.{v}.{module}.lora_B.weight  [out, r]
   module in: linear_attn.in_proj_qkv, linear_attn.in_proj_a, linear_attn.in_proj_b,
              linear_attn.out_proj, self_attn.q_proj, self_attn.k_proj,
              self_attn.v_proj, self_attn.o_proj, mlp.up_proj, mlp.down_proj
   (in_proj_z and gate_proj are never adapted.)
   lora_A = released A unchanged.
   lora_B, core pass p>=1:  B * scale * (1 + pass_delta[pi] + rem_delta[ri])   (fp32 fold)
   lora_B, coda k < coda_lora_layers (only when T>1): B * scale
   scale = lora_alpha / r (= 32/16 = 2). Because scale is folded in,
   adapter_config.json sets lora_alpha == r, so the runtime PEFT scale is 1.
   A runtime applies y = base(x) + (x @ lora_A^T) @ lora_B^T (the reference casts
   both to the activation dtype first, as vLLM/Zig do).

2. adapter_config.json
     {"peft_type":"LORA","r":16,"lora_alpha":16,"base_model_name_or_path":<adapter name>,
      "target_modules":[...]}

3. loop.safetensors  (all F32, H = hidden size, R = entry/mixer rank 128)
     loop.entry.norm_s                [H]      RMSNorm weight, x*rsqrt(mean(x^2)+1e-5)*w (no +1)
     loop.entry.norm_a                [H]
     loop.entry.entry_a               [R, 2H]  input order [norm_s(m_prev), norm_a(anchor)]
     loop.entry.entry_b               [H, R]
     loop.p{p}.entry.gs               [H]      tanh(g_state_base + g_state_pass[pi] + g_state_rem[ri])
     loop.p{p}.entry.gm               [H]      g_mix_base + g_mix_pass[pi] + g_mix_rem[ri]
     loop.core{j}.mixer.norm          [H]
     loop.core{j}.mixer.mix_a         [R, H]
     loop.core{j}.mixer.mix_b         [H, R]
     loop.p{p}.core{j}.one_plus_dk    [H]      1 + delta_kappa + dkappa_pass[pi] + dkappa_rem[ri]
     loop.p{p}.core{j}.g              [H]      gamma + gamma_pass[pi] + gamma_rem[ri]
   for p = 1..T-1, j = 0..n_core-1.

4. loop_config.json
     {T, core_start, core_end, coda_lora_layers, entry_rank, mixer_rank, lora_rank,
      loop_cd_omega, loop_cd_ref:"prev", loop_cd_rms_match:true, t_max, source,
      lora_alpha_released, max_slot, slots:[[p, pi, ri], ...], n_virtual_layers}

Pass-slot indices: pi = p-1, ri = T-1-p, each clamped to [0, cap] with
cap = rows-1 (=6) and, when T_max is present and >= 2, cap = min(cap, T_max-2).

Math the engine must run with these (all FP32, cast to the activation dtype at the end):
    entry:  ns = norm_s(f32(m_prev)); na = norm_a(f32(anchor))
            s_hat = ns * sqrt(mean(af^2)+1e-6) / sqrt(mean(ns^2)+1e-6)
            delta = ([ns, na] @ entry_a^T) @ entry_b^T
            x = af + gs*(s_hat - af) + gm*delta
    mixer (before every core layer j of pass p, input x = residual stream):
            u = mixer.norm(f32(m_prev)); delta = (u @ mix_a^T) @ mix_b^T
            x = one_plus_dk * f32(x) + g * delta
    LoopCD (T>=2, omega != 0) on m_{T-1} with ref m_{T-2} ("prev"):
            h = m + omega*(m - ref); h *= sqrt(mean(m^2)+1e-6)/sqrt(mean(h^2)+1e-6)

CLI:
    python adapter_fold.py --adapter ckpt_200.safetensors [--meta ckpt_200.json] --T 2 --out DIR
    python adapter_fold.py --check DIR        # print a summary of a folded dir
"""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
from typing import Dict, Optional, Tuple

import torch

PEFT_PREFIX = "base_model.model.model.language_model.layers."

GDN_PROJS = ("linear_attn.in_proj_qkv", "linear_attn.in_proj_a", "linear_attn.in_proj_b", "linear_attn.out_proj")
ATTN_PROJS = ("self_attn.q_proj", "self_attn.k_proj", "self_attn.v_proj", "self_attn.o_proj")
MLP_PROJS = ("mlp.up_proj", "mlp.down_proj")
ALL_PROJS = GDN_PROJS + ATTN_PROJS + MLP_PROJS

DEFAULT_LOOP_CFG = {
    "core_start": 24, "core_end": 40, "mixer_rank": 128, "entry_rank": 128,
    "lora_rank": 16, "lora_alpha": 32.0, "coda_lora_rank": 16, "coda_lora_layers": 12,
    "per_pass_conditioning": True, "max_passes": 8, "mode": "gated_workspace",
}


# ----------------------------------------------------------------------------- helpers

def load_safetensors(path: str) -> Dict[str, torch.Tensor]:
    from safetensors.torch import load_file
    return load_file(str(path), device="cpu")


def save_safetensors(tensors: Dict[str, torch.Tensor], path: str, metadata: Optional[dict] = None) -> None:
    from safetensors.torch import save_file
    save_file({k: v.contiguous() for k, v in tensors.items()}, str(path), metadata=metadata)


def read_meta(adapter_path: str, meta_path: Optional[str] = None) -> dict:
    mp = Path(meta_path) if meta_path else Path(adapter_path).with_suffix(".json")
    if mp.is_file():
        return json.loads(mp.read_text())
    return {}


def loop_cfg_from_meta(meta: dict) -> dict:
    lc = dict(DEFAULT_LOOP_CFG)
    lc.update(meta.get("loop_config", {}))
    t_max = meta.get("T_max", lc.get("T_max", lc.get("t_max")))
    lc["t_max"] = int(t_max) if t_max is not None else None
    return lc


def default_omega(T: int) -> float:
    return 0.15 if T >= 3 else 0.0


def max_slot_for(t_max: Optional[int]) -> Optional[int]:
    return max(0, int(t_max) - 2) if (t_max is not None and int(t_max) >= 2) else None


def clamp_slot(idx: int, n_rows: int, max_slot: Optional[int]) -> int:
    cap = n_rows - 1
    if max_slot is not None:
        cap = min(cap, max(0, int(max_slot)))
    return max(0, min(int(idx), cap))


def pass_slots(p: int, T: int, n_rows: int, max_slot: Optional[int]) -> Tuple[int, int]:
    return clamp_slot(p - 1, n_rows, max_slot), clamp_slot(T - 1 - p, n_rows, max_slot)


def count_core_steps(raw: Dict[str, torch.Tensor]) -> int:
    n = 0
    while f"core_steps.{n}.mixer.mix_a" in raw:
        n += 1
    return n


def count_coda(raw: Dict[str, torch.Tensor]) -> int:
    ks = set()
    for k in raw:
        if k.startswith("coda."):
            ks.add(int(k.split(".")[1]))
    return (max(ks) + 1) if ks else 0


def peft_key(v: int, module: str, ab: str) -> str:
    return f"{PEFT_PREFIX}{v}.{module}.lora_{ab}.weight"


# ----------------------------------------------------------------------------- fold

@torch.no_grad()
def fold(raw: Dict[str, torch.Tensor], meta: dict, T: int, *,
         loop_cd_omega: Optional[float] = None, loop_cd_ref: str = "prev", loop_cd_rms_match: bool = True,
         n_core: Optional[int] = None, n_coda_lora: Optional[int] = None,
         source: str = "", lora_scale: float = 1.0, core_lora_scale: float = 1.0, coda_lora_scale: float = 1.0,
         mixer_scale: float = 1.0) -> Tuple[Dict[str, torch.Tensor], Dict[str, torch.Tensor], dict]:
    """Return (peft_lora_tensors, loop_tensors, loop_config) for a fixed T. All F32."""
    if T < 1:
        raise ValueError("T must be >= 1")
    lc = loop_cfg_from_meta(meta)
    cs = int(lc["core_start"])
    n_core = int(n_core) if n_core is not None else int(lc["core_end"]) - cs
    if count_core_steps(raw) < n_core:
        raise ValueError(f"adapter has {count_core_steps(raw)} core steps, need {n_core}")
    ce = cs + n_core
    n_coda = int(n_coda_lora) if n_coda_lora is not None else int(lc["coda_lora_layers"])
    n_coda = min(n_coda, count_coda(raw)) if count_coda(raw) else 0
    alpha = float(lc["lora_alpha"])
    t_max = lc.get("t_max")
    ms = max_slot_for(t_max)
    per_pass = bool(lc.get("per_pass_conditioning", True))
    n_rows = int(raw["workspace_entry.g_state_pass"].shape[0]) if "workspace_entry.g_state_pass" in raw else 1

    f = lambda k: raw[k].float()
    lora: Dict[str, torch.Tensor] = {}
    loop: Dict[str, torch.Tensor] = {}
    ranks = set()

    def fold_pair(prefix: str, slots: Optional[Tuple[int, int]], extra: float = 1.0):
        ka, kb = f"{prefix}.lora_a", f"{prefix}.lora_b"
        if ka not in raw or kb not in raw:
            return None
        a, b = f(ka), f(kb)
        r = a.shape[0]
        scale = ((alpha / float(r)) if (r > 0 and alpha > 0.0) else 1.0) * float(lora_scale) * float(extra)  # experiment knobs
        gate = torch.ones(r, dtype=torch.float32)
        if slots is not None and per_pass and f"{prefix}.pass_delta" in raw:
            pi, ri = slots
            gate = gate + f(f"{prefix}.pass_delta")[pi] + f(f"{prefix}.rem_delta")[ri]
        ranks.add(r)
        return a.clone().contiguous(), (b * (gate * scale).unsqueeze(0)).contiguous()

    slots_list = []
    if T > 1:
        loop["loop.entry.norm_s"] = f("workspace_entry.norm_s.weight")
        loop["loop.entry.norm_a"] = f("workspace_entry.norm_a.weight")
        loop["loop.entry.entry_a"] = f("workspace_entry.entry_a")
        loop["loop.entry.entry_b"] = f("workspace_entry.entry_b")
        for j in range(n_core):
            pfx = f"core_steps.{j}.mixer."
            loop[f"loop.core{j}.mixer.norm"] = f(pfx + "norm.weight")
            loop[f"loop.core{j}.mixer.mix_a"] = f(pfx + "mix_a")
            loop[f"loop.core{j}.mixer.mix_b"] = f(pfx + "mix_b")
        for p in range(1, T):
            pi, ri = pass_slots(p, T, n_rows, ms)
            slots_list.append([p, pi, ri])
            gs = f("workspace_entry.g_state_base").clone()
            gm = f("workspace_entry.g_mix_base").clone()
            if per_pass and "workspace_entry.g_state_pass" in raw:
                gs = gs + f("workspace_entry.g_state_pass")[pi] + f("workspace_entry.g_state_rem")[ri]
                gm = gm + f("workspace_entry.g_mix_pass")[pi] + f("workspace_entry.g_mix_rem")[ri]
            loop[f"loop.p{p}.entry.gs"] = torch.tanh(gs)
            loop[f"loop.p{p}.entry.gm"] = gm
            for j in range(n_core):
                pfx = f"core_steps.{j}.mixer."
                g = f(pfx + "gamma").clone()
                dk = f(pfx + "delta_kappa").clone()
                if per_pass and (pfx + "gamma_pass") in raw:
                    g = g + f(pfx + "gamma_pass")[pi] + f(pfx + "gamma_rem")[ri]
                    dk = dk + f(pfx + "dkappa_pass")[pi] + f(pfx + "dkappa_rem")[ri]
                # mixer_scale (experiment): 0 = no cross-pass mixer effect (res kept, nothing injected), 1 = as trained
                loop[f"loop.p{p}.core{j}.one_plus_dk"] = 1.0 + float(mixer_scale) * dk
                loop[f"loop.p{p}.core{j}.g"] = float(mixer_scale) * g
                v = cs + n_core * p + j
                for proj in ALL_PROJS:
                    pr = fold_pair(f"core_steps.{j}.layer.{proj}", (pi, ri), core_lora_scale)
                    if pr is not None:
                        lora[peft_key(v, proj, "A")], lora[peft_key(v, proj, "B")] = pr
        for k in range(n_coda):
            v = cs + n_core * T + k
            for proj in ALL_PROJS:
                pr = fold_pair(f"coda.{k}.{proj}", None, coda_lora_scale)
                if pr is not None:
                    lora[peft_key(v, proj, "A")], lora[peft_key(v, proj, "B")] = pr
    if len(ranks) > 1:
        raise ValueError(f"non-uniform LoRA ranks {ranks}; the alpha==r PEFT trick needs one rank")
    r = ranks.pop() if ranks else int(lc["lora_rank"])
    omega = default_omega(T) if loop_cd_omega is None else float(loop_cd_omega)
    cfg = {
        "T": int(T), "core_start": cs, "core_end": ce, "coda_lora_layers": n_coda,
        "entry_rank": int(lc["entry_rank"]), "mixer_rank": int(lc["mixer_rank"]), "lora_rank": r,
        "loop_cd_omega": omega, "loop_cd_ref": loop_cd_ref, "loop_cd_rms_match": bool(loop_cd_rms_match),
        "t_max": t_max, "source": source, "lora_alpha_released": alpha, "max_slot": ms,
        "slots": slots_list, "mode": lc.get("mode", "gated_workspace"), "lora_scale": float(lora_scale),
        "core_lora_scale": float(core_lora_scale), "coda_lora_scale": float(coda_lora_scale), "mixer_scale": float(mixer_scale),
    }
    return lora, loop, cfg


def write_dir(out_dir: str, lora: Dict[str, torch.Tensor], loop: Dict[str, torch.Tensor], cfg: dict) -> None:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    save_safetensors({k: v.float() for k, v in lora.items()}, out / "adapter_model.safetensors")
    save_safetensors({k: v.float() for k, v in loop.items()}, out / "loop.safetensors")
    targets = sorted({k[len(PEFT_PREFIX):].split(".", 1)[1].rsplit(".lora_", 1)[0].split(".")[-1] for k in lora})
    acfg = {"peft_type": "LORA", "r": cfg["lora_rank"], "lora_alpha": cfg["lora_rank"],
            "base_model_name_or_path": Path(cfg["source"]).stem or "looped-adapter",
            "target_modules": targets}
    (out / "adapter_config.json").write_text(json.dumps(acfg, indent=1) + "\n", newline="\n")
    (out / "loop_config.json").write_text(json.dumps(cfg, indent=1) + "\n", newline="\n")


def read_dir(d: str) -> Tuple[Dict[str, torch.Tensor], Dict[str, torch.Tensor], dict]:
    d = Path(d)
    cfg = json.loads((d / "loop_config.json").read_text())
    acfg = json.loads((d / "adapter_config.json").read_text())
    if float(acfg.get("lora_alpha", acfg["r"])) != float(acfg["r"]):
        raise ValueError("folded dir must have lora_alpha == r (scale already folded into lora_B)")
    lora = load_safetensors(d / "adapter_model.safetensors")
    loop = load_safetensors(d / "loop.safetensors") if (d / "loop.safetensors").is_file() else {}
    return lora, loop, cfg


# ----------------------------------------------------------------------------- synthetic adapters (tests / smoke)

@torch.no_grad()
def make_raw_adapter(*, hidden: int, layer_kinds_core, layer_kinds_coda, proj_dims: Dict[str, Tuple[int, int]],
                     rank: int = 16, entry_rank: int = 128, mixer_rank: int = 128, rows: int = 7,
                     mode: str = "zero", seed: int = 0, std: float = 0.02) -> Dict[str, torch.Tensor]:
    """Build an adapter dict with the released schema.

    mode="zero": every gate/delta is zero (gs=tanh(0)=0, gm=0, gamma=0, delta_kappa=0,
                 lora_b=0, pass/rem deltas=0) -> the looped model must equal the plain one.
    mode="random": small random values everywhere (norm weights around 1).
    layer_kinds_*: list of "linear_attention"/"full_attention" per core / coda layer.
    proj_dims: proj -> (in, out).
    """
    g = torch.Generator().manual_seed(seed)
    rnd = (lambda *s: torch.randn(*s, generator=g) * std) if mode == "random" else (lambda *s: torch.zeros(*s))
    ones = (lambda n: 1.0 + torch.randn(n, generator=g) * 0.1) if mode == "random" else (lambda n: torch.ones(n))
    nz = lambda *s: torch.randn(*s, generator=g) * std  # A matrices are nonzero even in zero mode
    H = hidden
    t: Dict[str, torch.Tensor] = {}
    t["workspace_entry.norm_s.weight"] = ones(H)
    t["workspace_entry.norm_a.weight"] = ones(H)
    t["workspace_entry.entry_a"] = nz(entry_rank, 2 * H)
    t["workspace_entry.entry_b"] = nz(H, entry_rank)
    big = (lambda *s: torch.randn(*s, generator=g) * 0.5) if mode == "random" else (lambda *s: torch.zeros(*s))
    t["workspace_entry.g_state_base"] = big(H)
    t["workspace_entry.g_mix_base"] = big(H)
    for n in ("g_state_pass", "g_state_rem", "g_mix_pass", "g_mix_rem"):
        t[f"workspace_entry.{n}"] = big(rows, H)

    def lora_set(prefix, kind, gated):
        projs = (GDN_PROJS if kind == "linear_attention" else ATTN_PROJS) + MLP_PROJS
        for proj in projs:
            i, o = proj_dims[proj]
            t[f"{prefix}.{proj}.lora_a"] = nz(rank, i)
            t[f"{prefix}.{proj}.lora_b"] = rnd(o, rank)
            if gated:
                t[f"{prefix}.{proj}.pass_delta"] = big(rows, rank)
                t[f"{prefix}.{proj}.rem_delta"] = big(rows, rank)

    for j, kind in enumerate(layer_kinds_core):
        pfx = f"core_steps.{j}.mixer."
        t[pfx + "norm.weight"] = ones(H)
        t[pfx + "gamma"] = big(H)
        t[pfx + "delta_kappa"] = rnd(H) * 5
        t[pfx + "mix_a"] = nz(mixer_rank, H)
        t[pfx + "mix_b"] = nz(H, mixer_rank)
        for n in ("gamma_pass", "gamma_rem"):
            t[pfx + n] = big(rows, H)
        for n in ("dkappa_pass", "dkappa_rem"):
            t[pfx + n] = rnd(rows, H) * 5
        lora_set(f"core_steps.{j}.layer", kind, True)
    for k, kind in enumerate(layer_kinds_coda):
        lora_set(f"coda.{k}", kind, False)
    return t


# ----------------------------------------------------------------------------- CLI

def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--adapter", help="released adapter .safetensors")
    ap.add_argument("--meta", help="adapter .json (default: next to --adapter)")
    ap.add_argument("--T", type=int, default=2)
    ap.add_argument("--out", help="output directory")
    ap.add_argument("--loop-cd-omega", type=float, default=None, help="default 0.15 if T>=3 else 0")
    ap.add_argument("--loop-cd-ref", default="prev", choices=["prev", "first"])
    ap.add_argument("--no-loop-cd-rms-match", action="store_true")
    ap.add_argument("--lora-scale", type=float, default=1.0,
                    help="experiment: multiply every folded LoRA delta (core passes + coda) by this (1 = as trained)")
    ap.add_argument("--core-lora-scale", type=float, default=1.0, help="experiment: the second-pass core LoRA only")
    ap.add_argument("--coda-lora-scale", type=float, default=1.0, help="experiment: the coda (layers 40-51) LoRA only")
    ap.add_argument("--mixer-scale", type=float, default=1.0,
                    help="experiment: cross-pass mixer strength (gate g and kappa scaled; 0 = no mixer effect)")
    ap.add_argument("--n-layers", type=int, default=64, help="physical decoder layers (64 for the 27B)")
    ap.add_argument("--check", help="print a summary of a folded dir and exit")
    ap.add_argument("--synthetic", choices=["zero", "random"],
                    help="instead of --adapter: a synthetic adapter at the 27B's shapes (zero = every gate / delta 0: the "
                         "looped model must equal the stock one; the engine's first GPU parity check)")
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    if a.check:
        lora, loop, cfg = read_dir(a.check)
        print(json.dumps(cfg, indent=1))
        print(f"adapter_model.safetensors: {len(lora)} tensors, "
              f"{sum(v.numel() for v in lora.values()):,} params")
        print(f"loop.safetensors: {len(loop)} tensors, {sum(v.numel() for v in loop.values()):,} params")
        vs = sorted({int(k[len(PEFT_PREFIX):].split(".")[0]) for k in lora})
        print(f"LoRA virtual layers: {vs[:3]} .. {vs[-3:]} ({len(vs)})" if vs else "no LoRA (T=1)")
        return
    if not ((a.adapter or a.synthetic) and a.out):
        ap.error("--adapter (or --synthetic) and --out are required")
    if a.synthetic:
        import looped_ref as R
        cfg27 = R.TextCfg.from_dict({
            "hidden_size": 5120, "intermediate_size": 17408, "num_hidden_layers": 64, "full_attention_interval": 4,
            "num_attention_heads": 24, "num_key_value_heads": 4, "head_dim": 256, "linear_num_key_heads": 16,
            "linear_key_head_dim": 128, "linear_num_value_heads": 48, "linear_value_head_dim": 128,
            "linear_conv_kernel_dim": 4, "vocab_size": 248320,
            "rope_parameters": {"rope_theta": 1e7, "partial_rotary_factor": 0.25}})
        raw = make_raw_adapter(hidden=5120, layer_kinds_core=cfg27.layer_types[24:40], layer_kinds_coda=cfg27.layer_types[40:52],
                               proj_dims=cfg27.proj_dims(), mode=a.synthetic, seed=a.seed)
        meta = {"loop_config": {}, "T_max": 4}
        a.adapter = f"synthetic-{a.synthetic}"
    else:
        raw = load_safetensors(a.adapter)
        meta = read_meta(a.adapter, a.meta)
    lora, loop, cfg = fold(raw, meta, a.T, loop_cd_omega=a.loop_cd_omega, loop_cd_ref=a.loop_cd_ref,
                           loop_cd_rms_match=not a.no_loop_cd_rms_match, source=os.path.basename(a.adapter),
                           lora_scale=a.lora_scale, core_lora_scale=a.core_lora_scale,
                           coda_lora_scale=a.coda_lora_scale, mixer_scale=a.mixer_scale)
    cfg["n_virtual_layers"] = a.n_layers + (cfg["core_end"] - cfg["core_start"]) * (a.T - 1)
    write_dir(a.out, lora, loop, cfg)
    print(f"wrote {a.out}: T={a.T} lora={len(lora)} loop={len(loop)} slots={cfg['slots']} "
          f"omega={cfg['loop_cd_omega']} t_max={cfg['t_max']}")


if __name__ == "__main__":
    main()
