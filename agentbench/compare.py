#!/usr/bin/env python3
"""Side-by-side agentbench runs: score, tool calls, wall time, generated tokens, repeated calls per task.
usage: compare.py NAME=RUN_DIR [NAME=RUN_DIR ...]"""
import json
import sys

runs = []
for arg in sys.argv[1:]:
    name, d = arg.split("=", 1)
    rows = {}
    for l in open(d.rstrip("/") + "/results.jsonl"):
        r = json.loads(l)
        rows[r["task"]] = r
    runs.append((name, rows))
tasks = sorted(set().union(*[set(r) for _, r in runs]))
hdr = "| task | " + " | ".join(f"{n} score | {n} calls | {n} time | {n} tokens | {n} repeats" for n, _ in runs) + " |"
print(hdr)
print("|---|" + "---|" * (5 * len(runs)))
for t in tasks:
    cells = []
    for _, rows in runs:
        r = rows.get(t)
        if not r:
            cells += ["-"] * 5
            continue
        cells += [format(r["score"], ".2f"), str(r.get("tool_calls")), format(r.get("wall_s", 0) / 60, ".1f") + " min",
                  str(r.get("completion_tokens")), str(r.get("repeated_calls"))]
    print(f"| {t} | " + " | ".join(cells) + " |")
for name, rows in runs:
    v = list(rows.values())
    n = max(1, len(v))
    print(f"{name}: score {sum(r['score'] for r in v) / n:.3f}, mean calls {sum(r.get('tool_calls', 0) for r in v) / n:.1f}, "
          f"mean time {sum(r.get('wall_s', 0) for r in v) / n / 60:.1f} min, tokens {sum(r.get('completion_tokens', 0) for r in v)}, "
          f"repeats {sum(r.get('repeated_calls', 0) for r in v)}")
