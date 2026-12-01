#!/usr/bin/env python3
"""Validate every task without a model: the untouched repo must score < 1 and the reference solution exactly 1.
usage: validate.py [task ...]   (CPU only: the sandbox image, no network, no GPU)"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

import agentbench as AB


def score(task: Path, work: Path):
    r = AB.sandbox(work, "python3 /check/check.py /workspace", extra=["-v", f"{task / 'check'}:/check:ro"])
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        return {"score": -1, "notes": r.stderr[-300:]}


def main():
    tdir = AB.HERE / "tasks"
    names = sys.argv[1:] or sorted(p.name for p in tdir.iterdir() if p.is_dir())
    bad = 0
    for n in names:
        task = tdir / n
        work = Path(tempfile.mkdtemp(prefix=f"validate-{n}-"))
        try:
            shutil.copytree(task / "repo", work, dirs_exist_ok=True)
            if (task / "setup.sh").is_file():
                shutil.copy(task / "setup.sh", work / ".setup.sh")
                r = AB.sandbox(work, "sh .setup.sh && rm -f .setup.sh")
                assert r.returncode == 0, r.stderr[-400:]
            s0 = score(task, work)
            r = AB.sandbox(work, "python3 /solution/apply.py /workspace",
                           extra=["-v", f"{task / 'check'}:/check:ro", "-v", f"{task / 'solution'}:/solution:ro"])
            assert r.returncode == 0, r.stderr[-400:]
            s1 = score(task, work)
            ok = 0 <= s0["score"] < 1 and s1["score"] == 1
            bad += not ok
            print(f"{'PASS' if ok else 'FAIL'} {n}: untouched {s0['score']} -> solution {s1['score']}  {s1.get('notes', '')[:200]} | {s0.get('notes', '')[:200]}")
        finally:
            shutil.rmtree(work, ignore_errors=True)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
