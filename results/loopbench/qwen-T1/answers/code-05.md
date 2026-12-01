

```python
"""Inclusive date ranges: merge, subtract, total."""
from datetime import date, timedelta
from bisect import bisect_left

__all__ = ["merge", "subtract", "total_days"]

ONE = timedelta(days=1)


def _check(r):
    s, e = r
    if s is None:
        raise ValueError(f"bad range {r}")
    if e is not None and s > e:
        raise ValueError(f"bad range {r}")
    return s, e


def _sort_key(se):
    s, e = se
    return (s, 0 if e is not None else 1, e if e is not None else date.min)


def merge(ranges):
    rs = sorted((_check(r) for r in ranges), key=_sort_key)
    if not rs:
        return []

    out = []
    cur_s, cur_e = rs[0]

    for s, e in rs[1:]:
        if cur_e is None:
            continue

        if s <= cur_e or (s - cur_e).days == 1:
            if e is None:
                cur_e = None
            elif e > cur_e:
                cur_e = e
        else:
            out.append((cur_s, cur_e))
            cur_s, cur_e = s, e

    out.append((cur_s, cur_e))
    return out


def subtract(ranges, holes):
    merged_ranges = merge(ranges)
    merged_holes = merge(holes)

    if not merged_ranges or not merged_holes:
        return merged_ranges

    hole_ends = [date.max if he is None else he for _, he in merged_holes]
    out = []

    for s, e in merged_ranges:
        i = bisect_left(hole_ends, s)
        cur = s

        while i < len(merged_holes):
            hs, he = merged_holes[i]

            if he is None:
                if e is not None and hs > e:
                    if cur <= e:
                        out.append((cur, e))
                    break

                if hs > cur:
                    end = hs - ONE
                    if cur <= end:
                        out.append((cur, end))

                return out

            if he < cur:
                i += 1
                continue

            if e is not None and hs > e:
                if cur <= e:
                    out.append((cur, e))
                break

            if hs > cur:
                end = hs - ONE
                if cur <= end:
                    out.append((cur, end))

            if he == date.max:
                return out

            cur = he + ONE
            i += 1

            if e is not None and cur > e:
                break
        else:
            if e is None or cur <= e:
                out.append((cur, e))

    return out


def total_days(ranges):
    merged = merge(ranges)

    for s, e in merged:
        if e is None:
            return None

    return sum((e - s).days + 1 for s, e in merged)
```