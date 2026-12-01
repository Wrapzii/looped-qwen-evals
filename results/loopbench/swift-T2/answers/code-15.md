

```python
"""Dependency ordering."""

import heapq

__all__ = ["CycleError", "order", "levels"]


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__("cycle: " + " -> ".join(map(str, cycle)))
        self.cycle = cycle


def _build_graph(deps):
    """Return (nodes, prereq_sets) where nodes is the full node set."""
    nodes = set(deps.keys())
    for ps in deps.values():
        nodes.update(ps)
    prereq = {n: set(deps.get(n, ())) for n in nodes}
    return nodes, prereq


def _find_cycle(nodes, prereq):
    """Find the smallest node on any cycle, then follow smallest prereq edges
    that stay on a cycle to build [a, b, ..., a]."""
    # Determine which nodes lie on a cycle.
    # A node is on a cycle if it can reach itself via prerequisite edges.
    # We do this by finding all nodes that are in strongly connected components
    # of size > 1, or that have a self-loop.

    # Build adjacency: x -> y means x is a prerequisite of y, i.e., x in prereq[y].
    # So from y we can go to each x in prereq[y].
    # A cycle is a sequence a, b, c, ..., a where a in prereq[b], b in prereq[c], etc.
    # So following prerequisite edges from y leads to x where x in prereq[y].

    # Find all nodes on cycles using Tarjan's SCC or simple reachability.
    # For each node, check if it can reach itself.
    # To be efficient, we can use the fact that a node is on a cycle iff
    # it belongs to an SCC of size >= 2 or has a self-loop.

    # Let's use a simple approach: for each node (in sorted order), do a DFS
    # to see if it can reach itself. The first such node is the smallest on a cycle.

    def can_reach_self(start):
        """Check if start can reach itself via prerequisite edges."""
        if start in prereq[start]:
            return True
        visited = set()
        stack = list(prereq[start])
        while stack:
            node = stack.pop()
            if node == start:
                return True
            if node in visited:
                continue
            visited.add(node)
            stack.extend(prereq[node])
        return False

    # Find the smallest node on any cycle.
    on_cycle = set()
    for n in sorted(nodes):
        if can_reach_self(n):
            on_cycle.add(n)
            # We need all nodes on cycles, not just the smallest.
            # But for the cycle path, we only need to follow from the smallest.
            # However, we need to know which nodes are on cycles to constrain
            # the path. Let's collect all nodes on cycles.
    
    # Collect all nodes on cycles.
    for n in nodes:
        if can_reach_self(n):
            on_cycle.add(n)

    if not on_cycle:
        return None

    start = min(on_cycle)

    # Now follow from start, at each step choosing the smallest prerequisite
    # that is also on a cycle, until we return to start.
    cycle = [start]
    current = start
    while True:
        # Find the smallest prerequisite of current that is on a cycle.
        candidates = [p for p in prereq[current] if p in on_cycle]
        if not candidates:
            # Should not happen if current is on a cycle.
            break
        nxt = min(candidates)
        if nxt == start:
            cycle.append(start)
            break
        cycle.append(nxt)
        current = nxt

    return cycle


def order(deps):
    nodes, prereq = _build_graph(deps)
    indeg = {n: len(prereq[n]) for n in nodes}
    users = {n: [] for n in nodes}
    for n in nodes:
        for p in prereq[n]:
            users[p].append(n)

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
        cycle = _find_cycle(nodes, prereq)
        if cycle is None:
            # Fallback: should not happen.
            rest = sorted(n for n in nodes if n not in set(out))
            raise CycleError(rest)
        raise CycleError(cycle)
    return out


def levels(deps):
    nodes, prereq = _build_graph(deps)
    order_list = order(deps)
    lvl = {}
    for n in order_list:
        lvl[n] = 1 + max((lvl[p] for p in prereq[n]), default=-1)
    out = {}
    for n, l in lvl.items():
        out.setdefault(l, []).append(n)
    return [sorted(out[k]) for k in sorted(out)]
```