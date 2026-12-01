

```python
"""Dependency ordering."""

import heapq

__all__ = ["CycleError", "order", "levels"]


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__("cycle: " + " -> ".join(map(str, cycle)))
        self.cycle = cycle


def _build_graph(deps):
    """Return (nodes, prereq) where prereq[n] is a sorted list of unique prerequisites."""
    nodes = set(deps.keys())
    for ps in deps.values():
        nodes.update(ps)
    prereq = {n: sorted(set(deps.get(n, []))) for n in nodes}
    return nodes, prereq


def _find_cycle(nodes, prereq):
    """Find the smallest node on any cycle, then follow smallest prereq edges on a cycle."""
    # Determine which nodes lie on at least one cycle.
    # A node is on a cycle iff it can reach itself via a non-empty path.
    # Build adjacency: x -> y means x is a prerequisite of y, i.e. x in prereq[y].
    # So from y we can go to each x in prereq[y].
    # A cycle is a sequence a0, a1, ..., ak=a0 where ai in prereq[ai+1].
    # So following prereq edges from a node.

    # Find all nodes that are on some cycle.
    # Use the approach: for each node, do DFS following prereq edges to see if it can reach itself.
    # But that's O(V*E). For simplicity and correctness, we'll do it.

    # Actually, let's find the smallest node on any cycle.
    # A node n is on a cycle if there's a path from n back to n following prereq edges.
    # i.e., n can reach n via one or more prereq edges.

    # Let's compute for each node whether it's on a cycle.
    on_cycle = set()
    for start in nodes:
        # DFS from start following prereq edges, see if we can get back to start
        stack = [start]
        visited = set()
        while stack:
            cur = stack.pop()
            if cur == start and len(visited) > 0:
                on_cycle.add(start)
                break
            if cur in visited:
                continue
            visited.add(cur)
            for p in prereq.get(cur, []):
                if p not in visited:
                    stack.append(p)
        # Also check: if start is in its own prereq chain directly
        # The DFS above handles this: if start's prereq includes start, we'll visit start again.
        # But we need to make sure we check if start is reachable from start.
        # The condition `cur == start and len(visited) > 0` handles the case where we come back.
        # But if start is a direct self-loop, prereq[start] contains start, so we push start,
        # then pop it, and cur == start and visited has start (len > 0), so we add it.

    if not on_cycle:
        return None

    # Find the smallest node on any cycle.
    start = min(on_cycle)

    # Now follow, at each step, the smallest prerequisite edge that stays on a cycle.
    cycle = [start]
    current = start
    while True:
        # Find the smallest prerequisite of current that is on a cycle.
        next_node = None
        for p in prereq.get(current, []):
            if p in on_cycle:
                next_node = p
                break
        if next_node is None:
            # Should not happen if current is on a cycle.
            break
        if next_node == start:
            cycle.append(start)
            break
        cycle.append(next_node)
        current = next_node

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
            # Fallback: should not happen, but just in case.
            rest = sorted(n for n in nodes if n not in set(out))
            cycle = rest + [rest[0]] if rest else []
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