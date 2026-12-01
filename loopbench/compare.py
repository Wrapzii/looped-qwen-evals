#!/usr/bin/env python3
"""Side-by-side comparison of two runs.

  python3 compare.py runs/A runs/B [--tie 0.01] [--md out.md]
Scores/tokens/wall are averaged over repeats per task; only tasks present in both runs are compared.
"""
import argparse, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import report


def per_task(run):
    acc = defaultdict(list)
    for r in report.load_results(run):
        acc[r["task"]].append(r)
    res = {}
    for t, rs in acc.items():
        n = len(rs)
        res[t] = {"category": rs[0]["category"], "score": sum(r["score"] for r in rs) / n,
                  "tok": sum(r.get("completion_tokens") or 0 for r in rs) / n, "wall": sum(r.get("wall_s") or 0 for r in rs) / n,
                  "trunc": sum(r.get("finish_reason") in ("timeout", "length", "error") for r in rs) / n}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--tie", type=float, default=0.01)
    ap.add_argument("--md", default=None)
    o = ap.parse_args()
    A, B = per_task(o.a), per_task(o.b)
    common = sorted(set(A) & set(B))
    L = [f"# compare  A={Path(o.a).name}  B={Path(o.b).name}", "",
         f"tasks compared: {len(common)} (only in A: {len(set(A) - set(B))}, only in B: {len(set(B) - set(A))})", "",
         "| task | cat | score A | score B | d score | tok A | tok B | d tok % | wall A | wall B | trunc A | trunc B | result |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    cat = defaultdict(lambda: {"n": 0, "sa": 0, "sb": 0, "ta": 0, "tb": 0, "wa": 0, "wb": 0, "w": 0, "l": 0, "t": 0, "xa": 0, "xb": 0})
    for t in common:
        a, b = A[t], B[t]
        d = b["score"] - a["score"]
        res = "B" if d > o.tie else ("A" if d < -o.tie else "tie")
        dt = 100 * (b["tok"] - a["tok"]) / a["tok"] if a["tok"] else 0
        L.append(f"| {t} | {a['category']} | {a['score']:.3f} | {b['score']:.3f} | {d:+.3f} | {a['tok']:.0f} | {b['tok']:.0f} | "
                 f"{dt:+.0f}% | {a['wall']:.0f} | {b['wall']:.0f} | {a['trunc']:.0%} | {b['trunc']:.0%} | {res} |")
        for k in (a["category"], "OVERALL"):
            c = cat[k]
            c["n"] += 1; c["sa"] += a["score"]; c["sb"] += b["score"]; c["ta"] += a["tok"]; c["tb"] += b["tok"]
            c["wa"] += a["wall"]; c["wb"] += b["wall"]; c["xa"] += a["trunc"]; c["xb"] += b["trunc"]
            c["w" if res == "B" else "l" if res == "A" else "t"] += 1
    L += ["", "| category | n | score A | score B | d score | tok A | tok B | wall A s | wall B s | score/1k tok A | B | trunc rate A | trunc rate B | B wins | A wins | ties |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for k in sorted(cat, key=lambda k: (k == "OVERALL", k)):
        c = cat[k]; n = c["n"]
        L.append(f"| {k} | {n} | {c['sa'] / n:.3f} | {c['sb'] / n:.3f} | {(c['sb'] - c['sa']) / n:+.3f} | {c['ta'] / n:.0f} | "
                 f"{c['tb'] / n:.0f} | {c['wa'] / n:.1f} | {c['wb'] / n:.1f} | {1000 * c['sa'] / max(1, c['ta']):.3f} | "
                 f"{1000 * c['sb'] / max(1, c['tb']):.3f} | {c['xa'] / n:.0%} | {c['xb'] / n:.0%} | {c['w']} | {c['l']} | {c['t']} |")
    md = "\n".join(L) + "\n"
    print(md)
    if o.md:
        Path(o.md).write_text(md)


if __name__ == "__main__":
    main()
