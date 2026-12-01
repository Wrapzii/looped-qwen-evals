#!/usr/bin/env python3
"""Compare your runs against the published results.

usage:
  python3 results/leaderboard.py                                  # published loopbench + agentbench tables
  python3 results/leaderboard.py --lb runs/my-model               # add your loopbench run (dir with results.jsonl)
  python3 results/leaderboard.py --ab runs/ab-my-model            # add your agentbench run
  python3 results/leaderboard.py --lb runs/my-model --per-task    # per-task loopbench scores side by side
"""
import argparse
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(d):
    rows = {}
    for f in [Path(d) / "results.jsonl", *sorted(Path(d).glob("ab-*/results.jsonl"))]:
        if f.is_file():
            for l in open(f):
                r = json.loads(l)
                rows[f"{r['task']}#{r.get('rep', 0)}"] = r
    return rows


def lb_table(runs, per_task):
    cats = ["code", "reasoning", "reverse", "w2s"]
    print("## loopbench\n")
    print("| config | tasks | score | " + " | ".join(cats) + " | mean tokens | cut |")
    print("|---|---|---|" + "---|" * len(cats) + "---|---|")
    for name, rows in runs:
        rs = list(rows.values())
        by = defaultdict(list)
        for r in rs:
            by[r["category"]].append(r["score"])
        cut = sum(r.get("finish_reason") in ("length", "timeout") for r in rs)
        print(f"| {name} | {len(rs)} | {sum(r['score'] for r in rs) / len(rs):.3f} | "
              + " | ".join(f"{sum(by[c]) / len(by[c]):.2f}" if by[c] else "-" for c in cats)
              + f" | {sum(r['completion_tokens'] for r in rs) / len(rs):,.0f} | {cut} |")
    if per_task:
        tasks = sorted({k for _, rows in runs for k in rows})
        print("\n| task | " + " | ".join(n for n, _ in runs) + " |")
        print("|---|" + "---|" * len(runs))
        for t in tasks:
            print(f"| {t.split('#')[0]} | " + " | ".join(f"{rows[t]['score']:.2f}" if t in rows else "-" for _, rows in runs) + " |")


def ab_table(runs):
    print("\n## agentbench\n")
    print("| config | sessions | score | mean calls | mean min | repeated calls | completion tokens |")
    print("|---|---|---|---|---|---|---|")
    for name, rows in runs:
        rs = list(rows.values())
        n = len(rs)
        print(f"| {name} | {n} | {sum(r['score'] for r in rs) / n:.3f} | {sum(r.get('tool_calls', 0) for r in rs) / n:.1f} | "
              f"{sum(r.get('wall_s', 0) for r in rs) / n / 60:.1f} | {sum(r.get('repeated_calls', 0) for r in rs)} | "
              f"{sum(r.get('completion_tokens') or 0 for r in rs):,} |")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lb", nargs="*", default=[], help="your loopbench run dirs")
    ap.add_argument("--ab", nargs="*", default=[], help="your agentbench run dirs")
    ap.add_argument("--per-task", action="store_true")
    ap.add_argument("--only", default="", help="comma-separated published configs to show (default: all)")
    a = ap.parse_args()
    keep = set(filter(None, a.only.split(",")))
    pub = lambda b: [(p.name, load(p)) for p in sorted((HERE / b).iterdir()) if p.is_dir() and (not keep or p.name in keep)]
    lb_table(pub("loopbench") + [(f"**{Path(d).name}**", load(d)) for d in a.lb], a.per_task)
    ab_table(pub("agentbench") + [(f"**{Path(d).name}**", load(d)) for d in a.ab])


if __name__ == "__main__":
    main()
