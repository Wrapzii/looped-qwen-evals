#!/usr/bin/env python3
"""Re-grade a run from its saved raw outputs with the current graders (no re-generation).

  python3 regrade.py runs/<run> [--tasks 'rev-*']
"""
import argparse, fnmatch, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "lib"))
import lbcommon as C
import report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--tasks", default="*")
    a = ap.parse_args()
    out = Path(a.run)
    rows = report.load_results(out)
    changed = 0
    for r in rows:
        if not fnmatch.fnmatch(r["task"], a.tasks):
            continue
        raw = json.loads((out / "raw" / f"{r['task']}-r{r.get('rep', 0)}.json").read_text())
        last = raw["turns"][-1] if raw.get("turns") else {}
        g = C.grade_full(C.TASKS / r["task"], raw["final_content"], last.get("reasoning", ""), r.get("finish_reason"))
        r["truncated"] = r.get("finish_reason") in C.TRUNCATED
        r["grade_source"] = g.get("source")
        r["fallback_raw"] = g.get("fallback_raw")
        new = round(g["score"], 4)
        if abs(new - r["score"]) > 1e-9:
            print(f"{r['task']} r{r.get('rep', 0)}: {r['score']:.3f} -> {new:.3f}")
            changed += 1
        r["score"], r["subs"], r["grade_notes"] = new, g.get("subs", {}), g.get("notes", "")
    (out / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(f"{changed} scores changed")
    print(report.summary_md(out))


if __name__ == "__main__":
    main()
