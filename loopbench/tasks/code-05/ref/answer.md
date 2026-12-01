<think>Working... {"decoy": 1}</think>
Here is the file:

```python
"""Inclusive date ranges: merge, subtract, total."""
from datetime import date, timedelta

__all__ = ["merge", "subtract", "total_days"]

ONE = timedelta(days=1)


def _check(r):
    s, e = r
    if s is None:
        raise ValueError(f"bad range {r}")
    if e is not None and s > e:
        raise ValueError(f"bad range {r}")
    return s, e


def _key(r):
    return (r[0], date.max if r[1] is None else r[1])


def merge(ranges):
    rs = sorted((_check(r) for r in ranges), key=_key)
    out = []
    for s, e in rs:
        if out:
            ps, pe = out[-1]
            if pe is None or s <= pe + ONE:
                if pe is not None and (e is None or e > pe):
                    out[-1][1] = e
                continue
        out.append([s, e])
    return [tuple(r) for r in out]


def subtract(ranges, holes):
    hs_ = merge(holes)
    out = []
    for s, e in merge(ranges):
        cur = s
        for hs, he in hs_:
            if cur is None:
                break
            if (he is not None and he < cur) or (e is not None and hs > e):
                continue
            if hs > cur:
                out.append((cur, hs - ONE))
            cur = None if he is None else he + ONE
        if cur is not None and (e is None or cur <= e):
            out.append((cur, e))
    return merge(out)


def total_days(ranges):
    m = merge(ranges)
    if any(e is None for _, e in m):
        return None
    return sum((e - s).days + 1 for s, e in m)
```
