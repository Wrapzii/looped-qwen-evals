"""Build code-change tasks from code_a/b/c definitions."""
import sys
from bcommon import write_task
import code_a, code_b, code_c

TEMPLATE = """You maintain the Python module `{module}.py` shown below.

## Change request

{request}

## Current `{module}.py`

```python
{original}```

## What to return

Return the COMPLETE updated `{module}.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import {module}`; keep the public
names. Do not include tests in the file.
"""


def build_one(t):
    original = t["original"]
    if t.get("ref"):
        ref = t["ref"]
    else:
        ref = original
        for old, new in t["edits"]:
            assert ref.count(old) == 1, (t["id"], old[:60])
            ref = ref.replace(old, new)
    prompt = TEMPLATE.format(module=t["module"], request=t["request"].strip(), original=original)
    n_tests = t["tests"].count("\ndef test_")
    spec = {"type": "code", "module": t["module"], "original": "original.py", "tests": "test_hidden.py",
            "n_tests": n_tests, "per_test": t.get("per_test", 20), "total_timeout": 240}
    write_task(t["id"], "code", t["title"], prompt, spec, "Here is the file:\n\n```python\n" + ref + "```\n",
               wrong_answer="Sorry, I cannot do that.",
               hidden_files={"original.py": original, "test_hidden.py": t["tests"], "ref.py": ref},
               difficulty=t.get("difficulty", "medium"))
    # unmodified original as a second "wrong" answer
    from bcommon import TASKS
    (TASKS / t["id"] / "ref" / "original.md").write_text("```python\n" + original + "```\n")


if __name__ == "__main__":
    only = sys.argv[1:]
    for t in code_a.T + code_b.T + code_c.T:
        if not only or t["id"] in only:
            build_one(t)
