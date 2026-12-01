

```python
"""Dependency ordering."""

__all__ = ["CycleError", "order", "levels"]

import heapq


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__("cycle: " + " -> ".join(map(str, cycle)))
        self.cycle = cycle


def _all_nodes(deps):
    nodes = set(deps)
    for ps in deps.values():
        nodes.update(ps)
    return nodes


def _build_graph(deps):
    nodes = _all_nodes(deps)
    indeg = {n: 0 for n in nodes}
    users = {n: [] for n in nodes}
    for n, ps in deps.items():
        for p in set(ps):
            indeg[n] += 1
            users[p].append(n)
    return nodes, indeg, users


def _find_cycle(deps):
    nodes = _all_nodes(deps)
    # A node lies on a cycle iff it can reach itself via prerequisite edges.
    on_cycle = set()
    for start in sorted(nodes):
        stack = [start]
        seen = set()
        while stack:
            n = stack.pop()
            if n == start:
                on_cycle.add(start)
                break
            if n in seen:
                continue
            seen.add(n)
            for p in deps.get(n, []):
                if p == start or p in on_cycle:
                    stack.append(p)
                elif p not in seen:
                    stack.append(p)
    if not on_cycle:
        return None
    start = min(on_cycle)
    # Follow, at each step, the smallest prerequisite edge that stays on a cycle.
    cycle = [start]
    cur = start
    while True:
        nxt = min(p for p in deps.get(cur, []) if p in on_cycle)
        if nxt == start:
            cycle.append(start)
            return cycle
        cycle.append(nxt)
        cur = nxt


def order(deps):
    nodes, indeg, users = _build_graph(deps)
    ready = [n for n in nodes if indeg[n] == 0]
    heapq.heapify(ready)
    out = []
    while ready:
        n = heapq.heappop(ready)
        out.append(n)
        for u in users[n]:
            indeg[u] -= 1
            if indeg[u] == 0:
                heapq.heappush(ready, u)
    if len(out) != len(nodes):
        cycle = _find_cycle(deps)
        if cycle is None:
            # Should not happen, but keep a deterministic fallback.
            rest = sorted(n for n in nodes if n not in set(out))
            cycle = rest + [rest[0]] if rest else []
        raise CycleError(cycle)
    return out


def levels(deps):
    lvl = {}
    for n in order(deps):
        lvl[n] = 1 + max((lvl[p] for p in deps.get(n, [])), default=-1)
    out = {}
    for n, l in lvl.items():
        out.setdefault(l, []).append(n)
    return [sorted(out[k]) for k in sorted(out)]
```