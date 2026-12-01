#!/usr/bin/env python3
"""Split loopbench reverse-engineering scores into comprehension vs hand computation, from saved answers (CPU only).

For every rev-* task whose spec is a `func` grader with json parts, the saved final answer is re-graded with the
loopbench grader and split into:
  func      fraction of hidden inputs the reconstructed function gets right (the reverse engineering itself)
  manual    mean of the hand-computed example answers q1, q2 (arithmetic / execution tracing)
  perfect   function right on every hidden input
Runs are NAME=DIR[::DIR..]; a later DIR's tasks replace an earlier one's (merged reruns).
usage: rev_breakdown.py --lb ../loopbench NAME=DIR[::DIR..] ...   [--tasks rev-01,..] [--per-task]
"""
from pathlib import Path
import argparse
import glob
import json
import os
import sys

ap = argparse.ArgumentParser()
ap.add_argument("--lb", default=str(Path(__file__).resolve().parent.parent / "loopbench"))
ap.add_argument("--tasks", default="")
ap.add_argument("--per-task", action="store_true")
ap.add_argument("runs", nargs="+")
a = ap.parse_args()
sys.path.insert(0, os.path.join(a.lb, "lib"))
import graders  # noqa: E402

tasks = sorted(os.path.basename(p) for p in glob.glob(os.path.join(a.lb, "tasks", "rev-*")))
if a.tasks:
    tasks = [t for t in tasks if t in a.tasks.split(",")]
specs = {t: json.load(open(os.path.join(a.lb, "tasks", t, "hidden", "spec.json"))) for t in tasks}
func_tasks = [t for t in tasks if specs[t].get("type") == "func"]
other = [t for t in tasks if t not in func_tasks]

table, per = [], {}
for spec in a.runs:
    name, dirs = spec.split("=", 1)
    raw, fin = {}, {}
    for d in dirs.split("::"):
        res = {}
        for l in open(os.path.join(d, "results.jsonl")):
            r = json.loads(l)
            res[r["task"]] = r
        for t in func_tasks:
            for p in sorted(glob.glob(os.path.join(d, "raw", t + "-r*.json"))):
                raw[t] = p
                fin[t] = res.get(t, {}).get("finish_reason")
    rows = {}
    for t in func_tasks:
        if t not in raw:
            continue
        content = json.load(open(raw[t]))["turns"][-1].get("content") or ""
        g = graders.auto_grade(content, os.path.join(a.lb, "tasks", t))
        subs = g.get("subs", {})
        qs = [v for k, v in subs.items() if k != "func_hidden_inputs" and k not in ("visible_cases", "none_cases")]
        rows[t] = {"score": g["score"], "func": subs.get("func_hidden_inputs", 0.0), "manual": sum(qs) / len(qs) if qs else None,
                   "cut": fin.get(t) in ("length", "timeout")}
    per[name] = rows
    n = len(rows)
    mf = sum(r["func"] for r in rows.values()) / max(1, n)
    man = [r["manual"] for r in rows.values() if r["manual"] is not None]
    table.append((name, n, sum(r["score"] for r in rows.values()) / max(1, n), mf, sum(man) / max(1, len(man)),
                  sum(r["func"] >= 0.9999 for r in rows.values()), sum(r["cut"] for r in rows.values())))

print(f"reverse-engineering tasks with a function grader: {len(func_tasks)} ({', '.join(func_tasks)})")
if other:
    print(f"(not split, other grader types: {', '.join(other)})")
print("(answers cut at the token cap count 0: never delivered; `cut` says how many)")
print("| config | tasks | combined (delivered answers) | functional correctness | manual computation | perfectly reconstructed | cut |")
print("|---|---|---|---|---|---|---|")
for name, n, sc, mf, man, pf, cut in table:
    print(f"| {name} | {n} | {sc:.3f} | {mf:.3f} | {man:.3f} | {pf}/{n} | {cut} |")
if a.per_task:
    names = [r[0] for r in table]
    print("\nper task, function correctness (manual q in brackets):")
    print("| task | " + " | ".join(names) + " |")
    print("|---|" + "---|" * len(names))
    for t in func_tasks:
        cells = []
        for nm in names:
            r = per[nm].get(t)
            if r is None:
                cells.append("-")
                continue
            man = "-" if r["manual"] is None else format(r["manual"], ".2f")
            cells.append(format(r["func"], ".2f") + f" ({man})" + (" cut" if r["cut"] else ""))
        print(f"| {t} | " + " | ".join(cells) + " |")
