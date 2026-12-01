You maintain the Python module `ranges.py` shown below.

## Change request

`merge` and `subtract` work on simple inputs but fail on edge cases. Make them correct for all of these:

- Ranges are inclusive `(start, end)` pairs of `datetime.date`; `end=None` means open-ended (extends forever).
- Adjacent ranges (one ends the day before the next starts) must be merged: `(Jan1,Jan5)` + `(Jan6,Jan9)` -> `(Jan1,Jan9)`.
- Input may be unsorted, contain duplicates, nested ranges, or be empty (-> `[]`).
- A range with `start > end` raises `ValueError`; so does a `None` start.
- Output is sorted by start, non-overlapping, non-adjacent, with open-ended ranges represented by `end=None`.
- `subtract(ranges, holes)` removes every day covered by any hole (holes may also be open-ended, unsorted, adjacent,
  overlapping) and returns merged ranges in the same normal form.
- `total_days(ranges)` returns the number of days covered (after merging), or `None` if any range is open-ended.

## Current `ranges.py`

```python
"""Inclusive date ranges: merge, subtract, total."""
from datetime import date, timedelta

__all__ = ["merge", "subtract", "total_days"]

ONE = timedelta(days=1)


def _check(r):
    s, e = r
    if s > e:
        raise ValueError(f"bad range {r}")
    return s, e


def merge(ranges):
    rs = sorted(_check(r) for r in ranges)
    out = [list(rs[0])]
    for s, e in rs[1:]:
        if s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return [tuple(r) for r in out]


def subtract(ranges, holes):
    out = []
    for s, e in merge(ranges):
        cur = s
        for hs, he in merge(holes):
            if he < cur or hs > e:
                continue
            if hs > cur:
                out.append((cur, hs - ONE))
            cur = he + ONE
        if cur <= e:
            out.append((cur, e))
    return out


def total_days(ranges):
    return sum((e - s).days + 1 for s, e in merge(ranges))
```

## What to return

Return the COMPLETE updated `ranges.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import ranges`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.