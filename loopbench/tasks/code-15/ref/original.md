```python
"""Dependency ordering."""

__all__ = ["CycleError", "order", "levels"]


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__("cycle: " + " -> ".join(map(str, cycle)))
        self.cycle = cycle


def order(deps):
    indeg = {n: len(set(p)) for n, p in deps.items()}
    users = {}
    for n, ps in deps.items():
        for p in set(ps):
            users.setdefault(p, []).append(n)
    ready = [n for n, d in indeg.items() if d == 0]
    out = []
    while ready:
        n = ready.pop()
        out.append(n)
        for u in users.get(n, []):
            indeg[u] -= 1
            if indeg[u] == 0:
                ready.append(u)
    if len(out) != len(indeg):
        rest = [n for n in indeg if n not in out]
        raise CycleError(rest)
    return out


def levels(deps):
    lvl = {}
    for n in order(deps):
        lvl[n] = 1 + max((lvl[p] for p in deps.get(n, [])), default=-1)
    out = {}
    for n, l in lvl.items():
        out.setdefault(l, []).append(n)
    return [out[k] for k in sorted(out)]
```
