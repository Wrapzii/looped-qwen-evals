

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
        if s <= last[1] + ONE if last[1] is not None else True:
            if e is None or (last[1] is not None and e > last[1]):
                last[1] = e
        else:
            out.append([s, e])
    return [tuple(r) for r in out]


def subtract(ranges, holes):
    out = []
    for s, e in merge(ranges):
        cur = s
        for hs, he in merge(holes):
            if he is None:
                # Open-ended hole: covers everything from hs onward.
                if hs <= e:
                    if cur < hs:
                        out.append((cur, hs - ONE))
                    cur = None
                    break
            if he < cur or hs > e:
                continue
            if hs > cur:
                out.append((cur, hs - ONE))
            cur = he + ONE
        if cur is not None and cur <= e:
            out.append((cur, e))
    return merge(out)


def total_days(ranges):
    merged = merge(ranges)
    for s, e in merged:
        if e is None:
            return None
    return sum((e - s).days + 1 for s, e in merged)
```