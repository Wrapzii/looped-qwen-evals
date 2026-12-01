

```python
"""Inclusive date ranges: merge, subtract, total."""
from datetime import date, timedelta

__all__ = ["merge", "subtract", "total_days"]

ONE = timedelta(days=1)


def _check(r):
    s, e = r
    if s is None:
        raise ValueError(f"bad range {r}: start is None")
    if e is not None and s > e:
        raise ValueError(f"bad range {r}")
    return s, e


def merge(ranges):
    rs = sorted(_check(r) for r in ranges)
    if not rs:
        return []
    out = [list(rs[0])]
    for s, e in rs[1:]:
        last = out[-1]
        le = last[1]
        # Merge if overlapping or adjacent (s == le + 1 day).
        if le is None or s <= le + ONE:
            if e is None or (le is not None and e > le):
                last[1] = e
        else:
            out.append([s, e])
    return [tuple(r) for r in out]


def subtract(ranges, holes):
    out = []
    for s, e in merge(ranges):
        cur = s
        for hs, he in merge(holes):
            if hs > e:
                break
            if hs > cur:
                out.append((cur, hs - ONE))
            if he is None:
                cur = None
                break
            if he + ONE > cur:
                cur = he + ONE
        if cur is not None and cur <= e:
            out.append((cur, e))
    return out


def total_days(ranges):
    m = merge(ranges)
    for s, e in m:
        if e is None:
            return None
    return sum((e - s).days + 1 for s, e in m)
```