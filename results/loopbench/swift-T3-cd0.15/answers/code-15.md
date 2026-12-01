

```python
"""Dependency ordering."""

import heapq

__all__ = ["CycleError", "order", "levels"]


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__("cycle: " + " -> ".join(map(str, cycle)))
        self.cycle = cycle


def _full_deps(deps):
    """Return a dict where every node (including prerequisite-only nodes) is a key."""
    full = {}
    for n, ps in deps.items():
        full[n] = list(ps)
    for n, ps in deps.items():
        for p in ps:
            if p not in full:
                full[p] = []
    return full


def _find_cycle(deps):
    """Find a cycle starting at the smallest node on any cycle.

    Returns a list [a, b, ..., a] where for consecutive x, y: x in deps[y].
    """
    # Find all nodes that lie on a cycle.
    # A node is on a cycle if it can reach itself via prerequisite edges.
    # Build reverse adjacency: for node y, deps[y] are its prerequisites.
    # Edge direction: x in deps[y] means x is a prerequisite of y.
    # So from y we can go to its prerequisites (x in deps[y]).
    # A cycle is a sequence a, b, c, ..., a where a in deps[b], b in deps[c], etc.
    # i.e., following prerequisite edges.

    # Find all nodes on any cycle using SCC (Tarjan's algorithm).
    full = _full_deps(deps)
    # For cycle detection, we follow prerequisite edges: from node y, go to each p in deps[y].
    # Build adjacency: y -> [p for p in deps[y]]
    adj = {n: list(ps) for n, ps in full.items()}

    # Tarjan's SCC
    index_counter = [0]
    index = {}
    lowlink = {}
    on_stack = {}
    stack = []
    sccs = []

    def strongconnect(v):
        # Set the initialization state of v
        index[v] = index_counter[0]
        lowlink[v] = index_counter[0]
        index_counter[0] += 1
        stack.append(v)
        on_stack[v] = True

        for w in adj.get(v, []):
            if w not in index:
                strongconnect(w)
                lowlink[v] = min(lowlink[v], lowlink[w])
            elif on_stack.get(w, False):
                lowlink[v] = min(lowlink[v], index[w])

        if lowlink[v] == index[v]:
            scc = []
            while True:
                w = stack.pop()
                on_stack[w] = False
                scc.append(w)
                if w == v:
                    break
            if len(scc) > 1:
                sccs.append(scc)
            else:
                # Self-loop
                v = scc[0]
                if v in adj.get(v, []):
                    sccs.append(scc)

    for v in full:
        if v not in index:
            strongconnect(v)

    # Collect all nodes on any cycle
    cycle_nodes = set()
    for scc in sccs:
        cycle_nodes.update(scc)

    if not cycle_nodes:
        return None

    # Start at the smallest node on any cycle
    start = min(cycle_nodes)

    # Follow smallest prerequisite edge that stays on a cycle
    cycle = [start]
    current = start
    while True:
        # Find the smallest prerequisite of current that is on a cycle
        candidates = [p for p in full.get(current, []) if p in cycle_nodes]
        if not candidates:
            break
        nxt = min(candidates)
        if nxt == start:
            cycle.append(start)
            break
        cycle.append(nxt)
        current = nxt

    return cycle


def order(deps):
    full = _full_deps(deps)
    indeg = {n: len(set(ps)) for n, ps in full.items()}
    users = {}
    for n, ps in full.items():
        for p in set(ps):
            users.setdefault(p, []).append(n)

    ready = [n for n, d in indeg.items() if d == 0]
    heapq.heapify(ready)
    out = []
    while ready:
        n = heapq.heappop(ready)
        out.append(n)
        for u in users.get(n, []):
            indeg[u] -= 1
            if indeg[u] == 0:
                heapq.heappush(ready, u)

    if len(out) != len(indeg):
        cycle = _find_cycle(full)
        if cycle is None:
            # Should not happen, but fallback
            rest = sorted(n for n in indeg if n not in out)
            raise CycleError(rest)
        raise CycleError(cycle)
    return out


def levels(deps):
    full = _full_deps(deps)
    lvl = {}
    for n in order(deps):
        lvl[n] = 1 + max((lvl[p] for p in full.get(n, [])), default=-1)
    out = {}
    for n, l in lvl.items():
        out.setdefault(l, []).append(n)
    return [sorted(out[k]) for k in sorted(out)]
```