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
