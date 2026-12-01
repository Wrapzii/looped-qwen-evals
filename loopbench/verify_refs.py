#!/usr/bin/env python3
"""Check every task: reference answer must score 1.0, trivial wrong answer must score low (<=0.25)."""
import argparse, glob, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import lbcommon as C


def check(td):
    td = Path(td)
    ref = C.grade_output(td, (td / "ref" / "answer.md").read_text())
    wrong = C.grade_output(td, (td / "ref" / "wrong.md").read_text())
    ok = ref["score"] >= 0.9999 and wrong["score"] <= 0.25
    orig = None
    if (td / "ref" / "original.md").exists():   # code tasks: unmodified file must score <= 0.5
        orig = C.grade_output(td, (td / "ref" / "original.md").read_text())
        ok = ok and orig["score"] <= 0.5
        wrong = dict(wrong, notes=f"{wrong.get('notes', '')} | original={orig['score']:.3f} {orig.get('notes', '')[:300]}")
    return td.name, ref, wrong, ok, orig


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", default="*")
    a = ap.parse_args()
    tds = sorted(glob.glob(str(C.TASKS / a.tasks)))
    bad = 0
    with ThreadPoolExecutor(4) as ex:
        for name, ref, wrong, ok, orig in ex.map(check, tds):
            bad += not ok
            print(f"{'OK ' if ok else 'BAD'} {name:10s} ref={ref['score']:.3f} wrong={wrong['score']:.3f}"
                  + (f" original={orig['score']:.3f}" if orig else "")
                  + ("" if ok else f"  ref_notes={ref.get('notes', '')[:300]} wrong_notes={wrong.get('notes', '')[:200]}"))
    print(f"{len(tds)} tasks, {bad} bad")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
