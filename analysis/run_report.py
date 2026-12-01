#!/usr/bin/env python3
"""Every number for every benchmark run: accuracy and tokens from the run's results, speed from the server.

For each run directory (loopbench `lb-*` with results.jsonl, or a knowledge `know-*.jsonl`), the server boot that
served it is found in server.log by matching the run's per-request completion-token counts against that boot's
REQ_DONE `gen` values (the multiset overlap; robust to interleaved production boots). From the matched requests:

  decode tok/s per request (mean, and token-weighted), DSpine tokens per verify step (acceptance: 1 = no draft
  accepted), prefill tok/s ((prompt - cached) / ttft), ttft, peers (concurrent requests), total decode seconds.
From the run: score, mean completion tokens, cut (length / timeout), wall seconds (sum and mean), per category.
The config comes from the window's launch file (model, fold T / LoopCD omega, RYS, draft depths, KV pool).

usage: run_report.py [--log SERVER_LOG] [--md OUT.md] RUN_DIR_OR_FILE...   (stdlib only)
"""
from pathlib import Path
import argparse
import collections
import glob
import json
import os
import re
import subprocess

LOG = os.environ.get("XEN_SERVER_LOG", "server.log")  # the inference server log with REQ_DONE lines


def segments(log):
    """[{port, loop, rys, reqs: [dict]}] per server boot, from the grep'd marker lines."""
    pat = r"^(card 0:|server: serving on|qwen35 model: looped core|qwen35 model: RYS|REQ_DONE )"
    out = subprocess.run(["grep", "-a", "-E", pat, log], capture_output=True, text=True, errors="replace").stdout
    segs, cur = [], None
    for line in out.splitlines():
        if line.startswith("card 0:"):
            cur = {"port": None, "loop": "", "rys": "", "reqs": []}
            segs.append(cur)
        elif cur is None:
            continue
        elif line.startswith("server: serving on"):
            m = re.search(r":(\d+) \(model ([^,]+)", line)
            if m:
                cur["port"], cur["served"] = int(m.group(1)), m.group(2)
        elif "looped core" in line:
            cur["loop"] = line.split("qwen35 model: ")[1]
        elif "RYS:" in line:
            cur["rys"] = line.split("RYS: ")[1]
        elif line.startswith("REQ_DONE"):
            kv = dict(x.split("=", 1) for x in line.split()[1:] if "=" in x)
            try:
                cur["reqs"].append({k: float(kv[k]) for k in ("prompt", "cached", "gen", "ttft_s", "decode_s", "tok_s", "steps", "tok_per_step", "peers")})
            except (KeyError, ValueError):
                pass
    return segs


def load_run(path):
    """(name, rows [{task/id, category, score, tokens, cut, wall}], window dir)"""
    if os.path.isdir(path):
        rows = []
        for l in open(os.path.join(path, "results.jsonl")):
            r = json.loads(l)
            rows.append({"id": r["task"], "category": r["category"], "score": float(r["score"]), "tokens": int(r["completion_tokens"] or 0),
                         "cut": r["finish_reason"] in ("length", "timeout"), "wall": float(r.get("wall_s") or 0)})
        return os.path.basename(path.rstrip("/")), rows, os.path.dirname(path.rstrip("/"))
    rows = []
    for l in open(path):
        r = json.loads(l)
        rows.append({"id": r["id"], "category": r["set"], "score": float(r["ok"]), "tokens": int(r["tokens"]),
                     "cut": r.get("finish") == "length", "wall": float(r.get("wall") or 0)})
    return os.path.basename(path), rows, os.path.dirname(path)


def config(wdir, name):
    """model / fold / RYS / depths / pool from the window's launch file for this config."""
    c = re.sub(r"^(lb-|know-)", "", name).replace(".jsonl", "").replace("-nothink", "")
    f = os.path.join(wdir, f"launch-{c}.sh")
    if not os.path.isfile(f):
        return ""
    s = open(f).read()
    g = lambda pat: (re.search(pat, s) or [None, ""])[1]
    model = os.path.basename(g(r"--model (\S+)"))
    fold = os.path.basename(g(r"--loop (\S+)")) or "no loop"
    return f"{model} | {fold} | RYS {g(r'XEN_RYS=(\S+)') or '-'} | depths {g(r'--draft-depths (\S+)')} | pool {g(r'--kv-pool-tokens (\d+)')}"


def match(rows, segs):
    want = collections.Counter(r["tokens"] for r in rows if r["tokens"] > 0)
    best, bi = 0, -1
    for i, s in enumerate(segs):
        if s.get("port") != 8110:
            continue
        have = collections.Counter(int(q["gen"]) for q in s["reqs"])
        ov = sum((want & have).values())
        if ov > best:
            best, bi = ov, i
    return bi, best


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else float("nan")


def report(path, segs):
    name, rows, wdir = load_run(path)
    i, ov = match(rows, segs)
    seg = segs[i] if i >= 0 else {"reqs": [], "loop": "", "rys": ""}
    toks = collections.Counter(r["tokens"] for r in rows)
    reqs = []
    for q in seg["reqs"]:  # the run's own requests (the window's texts / other passes excluded)
        g = int(q["gen"])
        if toks[g] > 0:
            toks[g] -= 1
            reqs.append(q)
    n = len(rows)
    d = {
        "run": f"{os.path.basename(wdir)}/{name}", "config": config(wdir, name),
        "server": (seg["loop"] or "no loop") + (f"; RYS {seg['rys']}" if seg["rys"] else ""),
        "n": n, "score": mean(r["score"] for r in rows), "tokens": mean(r["tokens"] for r in rows),
        "cut": sum(r["cut"] for r in rows), "wall_sum_min": sum(r["wall"] for r in rows) / 60, "wall_mean_s": mean(r["wall"] for r in rows),
        "matched": f"{len(reqs)}/{n}",
        "decode_tok_s": mean(q["tok_s"] for q in reqs if q["gen"] >= 256),
        "decode_tok_s_weighted": sum(q["gen"] for q in reqs) / max(1e-9, sum(q["decode_s"] for q in reqs)),
        "tok_per_step": mean(q["tok_per_step"] for q in reqs if q["gen"] >= 256),
        "prefill_tok_s": mean((q["prompt"] - q["cached"]) / q["ttft_s"] for q in reqs if q["ttft_s"] > 0 and q["prompt"] > q["cached"]),
        "ttft_s": mean(q["ttft_s"] for q in reqs), "peers": mean(q["peers"] for q in reqs),
        "decode_min": sum(q["decode_s"] for q in reqs) / 60,
        "cats": {c: (len(v), mean(r["score"] for r in v), mean(r["tokens"] for r in v))
                 for c, v in sorted(collections.defaultdict(list, {k: [r for r in rows if r["category"] == k] for k in {r["category"] for r in rows}}).items())},
    }
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--log", default=LOG)
    ap.add_argument("--md")
    ap.add_argument("--json")
    a = ap.parse_args()
    segs = segments(a.log)
    paths = [p for x in a.paths for p in sorted(glob.glob(x))
             if (os.path.isdir(p) and os.path.isfile(os.path.join(p, "results.jsonl"))) or p.endswith(".jsonl")]
    ds = [report(p, segs) for p in paths]
    hdr = ("| run | config | n | score | tokens | cut | wall mean s | decode tok/s | tok/s (weighted) | tokens/step | "
           "prefill tok/s | ttft s | peers | matched |")
    lines = [hdr, "|" + "---|" * 14]
    for d in ds:
        lines.append(f"| {d['run']} | {d['config']} | {d['n']} | {d['score']:.3f} | {d['tokens']:.0f} | {d['cut']} | {d['wall_mean_s']:.0f} | "
                     f"{d['decode_tok_s']:.1f} | {d['decode_tok_s_weighted']:.1f} | {d['tok_per_step']:.2f} | {d['prefill_tok_s']:.0f} | "
                     f"{d['ttft_s']:.2f} | {d['peers']:.2f} | {d['matched']} |")
    lines.append("")
    for d in ds:
        lines.append(f"- {d['run']}: " + ", ".join(f"{c} {k[1]:.2f} ({k[2]:.0f} tok, n={k[0]})" for c, k in d["cats"].items()))
    out = "\n".join(lines)
    print(out)
    if a.md:
        open(a.md, "w").write(out + "\n")
    if a.json:
        json.dump(ds, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
