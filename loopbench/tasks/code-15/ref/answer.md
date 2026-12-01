<think>Working... {"decoy": 1}</think>
Here is the file:

```python
"""Dependency ordering."""
import heapq

__all__ = ["CycleError", "order", "levels"]


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__("cycle: " + " -> ".join(map(str, cycle)))
        self.cycle = cycle


def _norm(deps):
    g = {n: set(p) for n, p in deps.items()}
    for ps in list(g.values()):
        for p in ps:
            g.setdefault(p, set())
    return g


def _find_cycle(g, remaining):
    # nodes on cycles: those in remaining that can reach themselves via user edges p->n (p in g[n])
    users = {n: set() for n in remaining}
    for n in remaining:
        for p in g[n]:
            if p in remaining:
                users[p].add(n)
    def path(start):
        # BFS from start along p -> user edges back to start
        prev = {}
        frontier = [start]
        seen = set()
        while frontier:
            nxt = []
            for x in sorted(frontier):
                for y in sorted(users[x]):
                    if y == start:
                        p = [x]
                        while p[-1] != start:
                            p.append(prev[p[-1]])
                        return [start] + p[::-1][1:] + [start] if len(p) > 1 or x != start else [start, start]
                    if y not in seen:
                        seen.add(y); prev[y] = x; nxt.append(y)
            frontier = nxt
        return None
    for s in sorted(remaining):
        c = path(s)
        if c:
            return c
    raise AssertionError("no cycle")


def order(deps):
    g = _norm(deps)
    indeg = {n: len(p) for n, p in g.items()}
    users = {n: [] for n in g}
    for n, ps in g.items():
        for p in ps:
            users[p].append(n)
    ready = [n for n, d in indeg.items() if d == 0]
    heapq.heapify(ready)
    out = []
    while ready:
        n = heapq.heappop(ready)
        out.append(n)
        for u in users[n]:
            indeg[u] -= 1
            if indeg[u] == 0:
                heapq.heappush(ready, u)
    if len(out) != len(g):
        rest = set(g) - set(out)
        raise CycleError(_find_cycle(g, rest))
    return out


def levels(deps):
    g = _norm(deps)
    lvl = {}
    for n in order(deps):
        lvl[n] = 1 + max((lvl[p] for p in g[n]), default=-1)
    out = {}
    for n, l in lvl.items():
        out.setdefault(l, []).append(n)
    return [sorted(out[k]) for k in sorted(out)]
```
