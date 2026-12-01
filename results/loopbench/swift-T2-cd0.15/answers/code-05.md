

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
    rs = sorted(_check(r) for r in ranges if r is not None)
    if not rs:
        return []
    out = [list(rs[0])]
    for s, e in rs[1:]:
        last = out[-1]
        # Merge if overlapping or adjacent (s == last_end + 1)
        if last[1] is None:
            # Already open-ended; absorb
            continue
        if s <= last[1] + ONE:
            if e is None:
                last[1] = None
            elif last[1] is None or e > last[1]:
                last[1] = e
        else:
            out.append([s, e])
    return [tuple(r) for r in out]


def subtract(ranges, holes):
    out = []
    for s, e in merge(ranges):
        cur = s
        cur_end = e
        for hs, he in merge(holes):
            if cur is None:
                break
            # Skip holes that end before current segment starts
            if he is not None and he < cur:
                continue
            # Skip holes that start after current segment ends
            if cur_end is not None and hs > cur_end:
                continue
            # Hole overlaps [cur, cur_end]
            if hs > cur:
                # Emit the part before the hole
                if cur_end is None:
                    out.append((cur, hs - ONE))
                else:
                    out.append((cur, min(hs - ONE, cur_end)))
            # Advance past the hole
            if he is None:
                cur = None
                cur_end = None
            else:
                cur = he + ONE
                if cur_end is not None and cur > cur_end:
                    cur = None
                    cur_end = None
        if cur is not None:
            out.append((cur, cur_end))
    return merge(out)


def total_days(ranges):
    merged = merge(ranges)
    for s, e in merged:
        if e is None:
            return None
    return sum((e - s).days + 1 for s, e in merged)
```