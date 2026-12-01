import json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks"
sys.path.insert(0, str(ROOT / "lib"))

GRADER_PY = '''import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
from graders import auto_grade


def grade(content, tdir):
    return auto_grade(content, tdir)
'''

JSON_FOOTER = ("\n\nWhen you are done, end your reply with your final answer as a single JSON object "
               "in a ```json fenced block, using exactly these keys:\n")


def json_footer(keys_desc):
    return JSON_FOOTER + "```json\n" + keys_desc.strip() + "\n```\n"


def write_task(tid, category, title, prompt, spec, ref_answer, wrong_answer="I am not sure.\n```json\n{}\n```",
               hidden_files=None, grader_py=None, difficulty="medium"):
    d = TASKS / tid
    if d.exists():
        shutil.rmtree(d)
    (d / "hidden").mkdir(parents=True)
    (d / "ref").mkdir()
    (d / "task.json").write_text(json.dumps({"id": tid, "category": category, "title": title,
                                             "difficulty": difficulty}, indent=1))
    (d / "prompt.md").write_text(prompt.strip() + "\n")
    (d / "hidden" / "spec.json").write_text(json.dumps(spec, indent=1))
    for name, content in (hidden_files or {}).items():
        (d / "hidden" / name).write_text(content)
    (d / "grader.py").write_text(grader_py or GRADER_PY)
    # reference answers are wrapped in a fake think block to exercise extraction
    (d / "ref" / "answer.md").write_text("<think>Working... {\"decoy\": 1}</think>\n" + ref_answer)
    (d / "ref" / "wrong.md").write_text(wrong_answer)
    print("wrote", tid)
