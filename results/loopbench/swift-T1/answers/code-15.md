

```python
"""Dependency ordering."""

import heapq

__all__ = ["CycleError", "order", "levels"]


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__("cycle: " + " -> ".join(map(str, cycle)))
        self.cycle = cycle


def _normalize(deps):
    nodes = set()
    dep_sets = {}

    for n, ps in deps.items():
        ps_set = set(ps)
        dep_sets[n] = ps_set
        nodes.add(n)
        nodes.update(ps_set)

    for n in nodes:
        dep_sets.setdefault(n, set())

    users = {n: set() for n in nodes}
    for n, ps in dep_sets.items():
        for p in ps:
            users[p].add(n)

    return nodes, dep_sets, users


def _sccs(nodes, users, rev):
    visited = set()
    finish = []

    for start in nodes:
        if start in visited:
            continue

        visited.add(start)
        stack = [(start, iter(users[start]))]

        while stack:
            v, it = stack[-1]
            try:
                w = next(it)
            except StopIteration:
                finish.append(v)
                stack.pop()
                continue

            if w not in visited:
                visited.add(w)
                stack.append((w, iter(users[w])))

    assigned = set()
    sccs = []

    for v in reversed(finish):
        if v in assigned:
            continue

        comp = []
        stack = [v]
        assigned.add(v)

        while stack:
            x = stack.pop()
            comp.append(x)

            for y in rev[x]:
                if y not in assigned:
                    assigned.add(y)
                    stack.append(y)

        sccs.append(comp)

    return sccs


def _find_cycle(nodes, dep_sets, users):
    sccs = _sccs(nodes, users, dep_sets)

    cycle_nodes = set()
    for comp in sccs:
        if len(comp) > 1:
            cycle_nodes.update(comp)
        else:
            n = comp[0]
            if n in users[n]:
                cycle_nodes.add(n)

    if not cycle_nodes:
        if nodes:
            n = min(nodes)
            return [n, n]
        return []

    start = min(cycle_nodes)

    comp = None
    for c in sccs:
        if start in c:
            comp = set(c)
            break

    if comp is None:
        comp = cycle_nodes

    path = [start]
    on_path = {start}
    stack = [(start, iter(sorted(users[start] & comp)))]

    while stack:
        v, it = stack[-1]
        try:
            w = next(it)
        except StopIteration:
            stack.pop()
            on_path.discard(v)
            path.pop()
            continue

        if w == start:
            return path + [start]

        if w not in on_path:
            on_path.add(w)
            path.append(w)
            stack.append((w, iter(sorted(users[w] & comp))))

    if start in users[start]:
        return [start, start]

    return [start, start]


def _order(nodes, dep_sets, users):
    indeg = {n: len(ps) for n, ps in dep_sets.items()}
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
        raise CycleError(_find_cycle(nodes, dep_sets, users))

    return out


def order(deps):
    nodes, dep_sets, users = _normalize(deps)
    return _order(nodes, dep_sets, users)


def levels(deps):
    nodes, dep_sets, users = _normalize(deps)
    topo = _order(nodes, dep_sets, users)

    lvl = {}
    for n in topo:
        ps = dep_sets[n]
        if ps:
            lvl[n] = 1 + max(lvl[p] for p in ps)
        else:
            lvl[n] = 0

    out = {}
    for n, l in lvl.items():
        out.setdefault(l, []).append(n)

    return [sorted(out[k]) for k in sorted(out)]
```