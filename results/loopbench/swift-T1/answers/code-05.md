

```python
"""Inclusive date ranges: merge, subtract, total."""
from datetime import date, timedelta

__all__ = ["merge", "subtract", "total_days"]

ONE = timedelta(days=1)
_MAX_ORD = date.max.toordinal()


def _check(r):
    s, e = r
    if s is None:
        raise ValueError(f"bad range {r}")
    if e is not None and s > e:
        raise ValueError(f"bad range {r}")
    return s.toordinal(), (e.toordinal() if e is not None else None)


def _merge_internal(rs):
    if not rs:
        return []

    rs = sorted(rs, key=lambda r: r[0])
    out = [list(rs[0])]

    for s, e in rs[1:]:
        if out[-1][1] is None:
            continue

        if s <= out[-1][1] + 1:
            out[-1][1] = None if e is None else max(out[-1][1], e)
        else:
            out.append([s, e])

    return [tuple(r) for r in out]


def _to_public(rs):
    return [
        (date.fromordinal(s), date.fromordinal(e) if e is not None else None)
        for s, e in rs
    ]


def merge(ranges):
    return _to_public(_merge_internal([_check(r) for r in ranges]))


def subtract(ranges, holes):
    base = _merge_internal([_check(r) for r in ranges])
    hole = _merge_internal([_check(r) for r in holes])

    pieces = []
    for s, e in base:
        cur = s

        for hs, he in hole:
            if he is not None and he < cur:
                continue
            if e is not None and hs > e:
                continue

            if hs > cur:
                pieces.append((cur, hs - 1))

            if he is None:
                cur = None
                break

            cur = he + 1
            if cur > _MAX_ORD:
                cur = None
                break
            if e is not None and cur > e:
                break

        if cur is not None and (e is None or cur <= e):
            pieces.append((cur, e))

    return _to_public(_merge_internal(pieces))


def total_days(ranges):
    total = 0
    for s, e in _merge_internal([_check(r) for r in ranges]):
        if e is None:
            return None
        total += e - s + 1
    return total
```