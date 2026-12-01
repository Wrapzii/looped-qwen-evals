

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
    # Build reverse adjacency: for each node, which nodes list it as a prerequisite.
    # Edge direction: x in deps[y] means x is a prerequisite of y.
    # A cycle is x1 -> x2 -> ... -> xk -> x1 where xi in deps[xi+1].
    # So from node y, its prerequisites are the "next" nodes in the cycle.
    
    # Find all nodes that lie on any cycle.
    # A node is on a cycle if it can reach itself via prerequisite edges.
    # Use iterative DFS from each node to find cycle members.
    
    # First, find the smallest node that is on any cycle.
    # A node n is on a cycle if there's a path from n back to n following prereq edges.
    
    # For efficiency, we can use the concept of "on cycle" detection.
    # Let's do: for each node in sorted order, check if it's on a cycle.
    
    for start in sorted(nodes):
        # Check if start is on a cycle by doing DFS from start's prerequisites
        # and seeing if we can get back to start.
        visited = set()
        stack = [start]
        while stack:
            node = stack.pop()
            if node == start and len(visited) > 0:
                # We found a cycle back to start
                return _build_cycle(start, nodes, prereq)
            if node in visited:
                continue
            visited.add(node)
            for p in prereq.get(node, []):
                if p not in visited:
                    stack.append(p)
        # If we didn't find a cycle back to start, it's not on a cycle.
    
    # Should not reach here if there is a cycle
    raise CycleError([sorted(nodes)[0]] * 2)


def _build_cycle(start, nodes, prereq):
    """Build a cycle starting and ending at `start` by following smallest prereq edges on a cycle."""
    cycle = [start]
    current = start
    while True:
        # Find the smallest prerequisite of current that is on a cycle (i.e., can reach start)
        # To keep it simple: follow the smallest prerequisite that can eventually get back to start.
        next_node = None
        for p in prereq.get(current, []):
            # Check if p can reach start (i.e., p is on a cycle through start)
            if _can_reach(p, start, nodes, prereq):
                next_node = p
                break
        if next_node is None:
            # Should not happen if start is on a cycle
            break
        if next_node == start:
            cycle.append(start)
            break
        cycle.append(next_node)
        current = next_node
    return cycle


def _can_reach(src, dst, nodes, prereq):
    """Check if dst is reachable from src following prerequisite edges."""
    if src == dst:
        return True
    visited = set()
    stack = [src]
    while stack:
        node = stack.pop()
        if node == dst:
            return True
        if node in visited:
            continue
        visited.add(node)
        for p in prereq.get(node, []):
            if p not in visited:
                stack.append(p)
    return False


def order(deps):
    nodes, prereq = _build_graph(deps)
    indeg = {n: len(prereq[n]) for n in nodes}
    users = {n: [] for n in nodes}
    for n, ps in prereq.items():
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

    if len(out) != len(nodes):
        cycle = _find_cycle(nodes, prereq)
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