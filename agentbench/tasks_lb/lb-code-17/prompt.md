You maintain the Python module `justify.py` shown below.

## Change request

`justify(text, width)` should produce fully justified lines but has bugs. Required behaviour:

- Words are maximal runs of non-whitespace. Greedy line filling: a line takes as many words as fit with single spaces
  (a line whose words plus single spaces is EXACTLY `width` long fits).
- Every line except the last is padded to exactly `width` by distributing extra spaces between words, giving the
  left-most gaps one extra space first when they cannot be evenly distributed.
- A line with a single word is left-aligned and padded with trailing spaces to `width`.
- The last line is left-aligned with single spaces and padded with trailing spaces to `width`.
- A word longer than `width` is put on its own line unchanged (no padding, no splitting).
- Empty/whitespace-only text returns `[]`. `width < 1` raises ValueError.

## Current `justify.py`

```python
"""Full text justification."""

__all__ = ["justify"]


def justify(text, width):
    words = text.split(" ")
    lines, cur = [], []
    for w in words:
        if cur and len(" ".join(cur + [w])) >= width:
            lines.append(cur)
            cur = []
        cur.append(w)
    if cur:
        lines.append(cur)
    out = []
    for i, ws in enumerate(lines):
        if i == len(lines) - 1 or len(ws) == 1:
            out.append(" ".join(ws))
            continue
        gaps = len(ws) - 1
        spaces = width - sum(len(w) for w in ws)
        each, extra = divmod(spaces, gaps)
        line = ""
        for j, w in enumerate(ws[:-1]):
            line += w + " " * (each + (1 if j > gaps - extra else 0))
        out.append(line + ws[-1])
    return out
```

## What to return

Return the COMPLETE updated `justify.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import justify`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.