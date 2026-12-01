"""Grade with loopbench's own grader: ANSWER.md, else the agent's final message. One JSON line."""
import json
import sys
from pathlib import Path

import os
# loopbench lives at <repo>/loopbench (this file: <repo>/agentbench/tasks_lb/<task>/check/host_check.py)
LB = os.environ.get("LOOPBENCH_DIR", str(Path(__file__).resolve().parents[4] / "loopbench"))
TASK = 'code-12'
sys.path.insert(0, LB + "/lib")
import lbcommon  # noqa: E402

w = Path(sys.argv[1])
src, content = "ANSWER.md", ""
if (w / "ANSWER.md").is_file():
    content = (w / "ANSWER.md").read_text(errors="replace")
if not content.strip():
    src, content = "final message", (w / ".hermes_final.md").read_text(errors="replace") if (w / ".hermes_final.md").is_file() else ""
g = lbcommon.grade_output(LB + "/tasks/" + TASK, content)
print(json.dumps({"score": g["score"], "source": src, "subs": g.get("subs", {}), "notes": (g.get("notes") or "")[:500]}))
