

```python
"""Inclusive date ranges: merge, subtract, total."""
from datetime import date, timedelta

__all__ = ["merge", "subtract", "total_days"]

ONE = timedelta(days=1)


def _check(r):
    s, e = r
    if s is None:
        raise ValueError(f"bad range {r}: start must not be None")
    if e is not None and s > e:
        raise ValueError(f"bad range {r}")
    return s, e


def merge(ranges):
    rs = sorted(_check(r) for r in ranges)
    if not rs:
        return []
    out = [list(rs[0])]
    for s, e in rs[1:]:
        cur_s, cur_e = out[-1]
        if cur_e is None or s <= cur_e + ONE:
            if e is not None and (cur_e is None or e > cur_e):
                out[-1][1] = e
        else:
            out.append([s, e])
    return [tuple(r) for r in out]


def subtract(ranges, holes):
    merged_holes = merge(holes)
    out = []
    for s, e in merge(ranges):
        cur = s
        cur_end = e
        for hs, he in merged_holes:
            if he is not None and he < cur:
                continue
            if hs > cur_end:
                break
            if hs > cur:
                end = cur_end
                if he is not None:
                    end = min(cur_end, hs - ONE)
                out.append((cur, end))
            if he is None:
                cur_end = None
                break
            cur = he + ONE
            if cur > cur_end:
                break
        if cur_end is not None and cur <= cur_end:
            out.append((cur, cur_end))
    return merge(out)


def total_days(ranges):
    for s, e in merge(ranges):
        if e is None:
            return None
    return sum((e - s).days + 1 for s, e in merge(ranges))
```