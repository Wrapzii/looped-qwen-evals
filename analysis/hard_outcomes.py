#!/usr/bin/env python3
"""Outcome per task of a loopbench run: SOLVED (score >= 0.85), LOOPING (the last 20k characters of the answer
repeat themselves: share of 200-char windows seen before >= 0.2), EXHAUSTED (cut by the token cap, not looping),
WRONG/PARTIAL (finished with a wrong or partly right answer). Compared with other runs' scores on the same tasks.
usage: hard_outcomes.py RUN_DIR [--vs NAME=DIR[::DIR..] ...]"""
import argparse
import glob
import json
import os
from collections import Counter


def load(dirs):
    out = {}
    for d in dirs.split("::"):
        for l in open(os.path.join(d, "results.jsonl")):
            r = json.loads(l)
            out[r["task"]] = r
    return out


def repeat_share(text):
    tail = text[-20000:]
    if len(tail) < 4000:
        return 0.0
    ch = [tail[i:i + 200] for i in range(0, len(tail) - 200, 100)]
    c = Counter(ch)
    return sum(v - 1 for v in c.values() if v > 1) / max(1, len(ch))


ap = argparse.ArgumentParser()
ap.add_argument("run")
ap.add_argument("--vs", action="append", default=[])
a = ap.parse_args()
run = load(a.run)
vs = [(s.split("=", 1)[0], load(s.split("=", 1)[1])) for s in a.vs]
kinds = Counter()
for t, r in sorted(run.items()):
    raws = glob.glob(os.path.join(a.run, "raw", t + "-r*.json"))
    text = ""
    if raws:
        tu = json.load(open(raws[0]))["turns"][-1]
        text = (tu.get("reasoning") or "") + (tu.get("content") or "")
    rr = repeat_share(text)
    sc, fin = r["score"], r["finish_reason"]
    kind = "SOLVED" if sc >= 0.85 else "LOOPING" if rr >= 0.2 else "EXHAUSTED" if fin == "length" else "WRONG/PARTIAL"
    kinds[kind] += 1
    others = "  ".join(f"{n} {v[t]['score']:.2f}" if t in v else f"{n} -" for n, v in vs)
    print(f"{t:8} {kind:13} score {sc:.2f}  tokens {r.get('completion_tokens', 0):6}  finish {fin:7}  repeat {rr:.2f} | {others}")
print("outcomes:", dict(kinds))
