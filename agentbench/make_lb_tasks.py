#!/usr/bin/env python3
"""Turn loopbench's tasks into agentbench tasks (tasks_lb/lb-<id>): the same problem and the same trusted grader, but
solved as a full Hermes session with a sandbox (python3, gcc, objdump) instead of one completion.

Each generated task:
  prompt.md            the loopbench prompt + how to deliver the answer (/workspace/ANSWER.md)
  repo/                empty working directory
  check/host_check.py  grades ANSWER.md (else the agent's final message) with loopbench's own grader, on the host
  meta.json            category, the loopbench task id
usage: make_lb_tasks.py [--lb ../loopbench] [--out tasks_lb]
"""
import argparse
import json
import shutil
from pathlib import Path

NOTE = """

---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded."""

HOST_CHECK = '''"""Grade with loopbench's own grader: ANSWER.md, else the agent's final message. One JSON line."""
import json
import sys
from pathlib import Path

import os
# loopbench lives at <repo>/loopbench (this file: <repo>/agentbench/tasks_lb/<task>/check/host_check.py)
LB = os.environ.get("LOOPBENCH_DIR", str(Path(__file__).resolve().parents[4] / "loopbench"))
TASK = {task!r}
sys.path.insert(0, LB + "/lib")
import lbcommon  # noqa: E402

w = Path(sys.argv[1])
src, content = "ANSWER.md", ""
if (w / "ANSWER.md").is_file():
    content = (w / "ANSWER.md").read_text(errors="replace")
if not content.strip():
    src, content = "final message", (w / ".hermes_final.md").read_text(errors="replace") if (w / ".hermes_final.md").is_file() else ""
g = lbcommon.grade_output(LB + "/tasks/" + TASK, content)
print(json.dumps({{"score": g["score"], "source": src, "subs": g.get("subs", {{}}), "notes": (g.get("notes") or "")[:500]}}))
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lb", default=str(Path(__file__).resolve().parent.parent / "loopbench"))
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent / "tasks_lb"))
    a = ap.parse_args()
    out = Path(a.out)
    n = 0
    for t in sorted(Path(a.lb, "tasks").iterdir()):
        if not (t / "prompt.md").is_file():
            continue
        info = json.loads((t / "task.json").read_text()) if (t / "task.json").is_file() else {}
        d = out / f"lb-{t.name}"
        if d.exists():
            shutil.rmtree(d)
        (d / "repo").mkdir(parents=True)
        (d / "repo" / ".keep").write_text("")
        (d / "check").mkdir()
        (d / "prompt.md").write_text((t / "prompt.md").read_text() + NOTE)
        (d / "check" / "host_check.py").write_text(HOST_CHECK.format(task=t.name))
        (d / "meta.json").write_text(json.dumps({"category": info.get("category", t.name.split("-")[0]),
                                                 "lb_task": t.name, "difficulty": info.get("difficulty")}))
        n += 1
    print(f"wrote {n} tasks to {out}")


if __name__ == "__main__":
    main()
