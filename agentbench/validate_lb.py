#!/usr/bin/env python3
"""Validate the 55 combined tests (agentbench/tasks_lb): through each test's own checker (check/host_check.py, the
same one used to grade agent sessions), the loopbench reference answer must score exactly 1.0 and the known-wrong
answer (where one exists) strictly less. Code tasks run their hidden tests in Docker.
usage: validate_lb.py [lb-task ...]   (default: all)"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASKS = HERE / "tasks_lb"
LB = HERE.parent / "loopbench" / "tasks"


def grade(task: Path, answer: Path):
    w = Path(tempfile.mkdtemp(prefix="validate-lb-"))
    try:
        (w / "ANSWER.md").write_text(answer.read_text())
        r = subprocess.run([sys.executable, str(task / "check" / "host_check.py"), str(w)], capture_output=True, text=True, timeout=900)
        try:
            return json.loads(r.stdout.strip().splitlines()[-1])["score"]
        except (ValueError, IndexError, KeyError):
            return f"ERROR {r.stderr.strip()[-200:]}"
    finally:
        shutil.rmtree(w, ignore_errors=True)


def main():
    names = sys.argv[1:] or sorted(p.name for p in TASKS.iterdir() if p.is_dir())
    bad = 0
    for n in names:
        task = TASKS / n
        ref = LB / n[3:] / "ref"
        good = grade(task, ref / "answer.md")
        wrong = grade(task, ref / "wrong.md") if (ref / "wrong.md").is_file() else None
        ok = good == 1.0 and (wrong is None or (isinstance(wrong, float) and wrong < 1.0))
        bad += not ok
        print(f"{'PASS' if ok else 'FAIL'} {n}: reference {good}  wrong {wrong}", flush=True)
    print(f"\n{len(names) - bad}/{len(names)} tests valid")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
