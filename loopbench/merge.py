#!/usr/bin/env python3
"""Merge a base run with a re-run of some tasks (e.g. truncated tasks re-run at a bigger token budget).

  python3 merge.py runs/base runs/rerun runs/merged
Rows of `rerun` replace the same (task, rep) rows of `base`. Raw outputs are copied so regrade.py works on the result.
"""
import json, shutil, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import report


def main():
    base, rerun, out = map(Path, sys.argv[1:4])
    (out / "raw").mkdir(parents=True, exist_ok=True)
    rows = {(r["task"], r.get("rep", 0)): (r, base) for r in report.load_results(base)}
    for r in report.load_results(rerun):
        rows[(r["task"], r.get("rep", 0))] = (dict(r, merged_from=rerun.name), rerun)
    for (t, rep), (r, src) in rows.items():
        shutil.copy(src / "raw" / f"{t}-r{rep}.json", out / "raw" / f"{t}-r{rep}.json")
    (out / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r, _ in sorted(rows.values(), key=lambda x: x[0]["task"])))
    meta = json.loads((base / "meta.json").read_text())
    meta["merged"] = f"{base.name} + {rerun.name} (rerun rows override)"
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    print(report.summary_md(out))


if __name__ == "__main__":
    main()
