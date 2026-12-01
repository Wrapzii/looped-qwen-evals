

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
    prereq = {n: [] for n in nodes}
    for n, ps in deps.items():
        prereq[n] = sorted(set(ps))
    return nodes, prereq


def _find_cycle(nodes, prereq):
    """Find the smallest node on any cycle, then follow smallest prereq edges on a cycle."""
    # Build reverse adjacency: for each node, which nodes list it as a prerequisite.
    # Edge direction: x in deps[y] means x is a prerequisite of y.
    # Cycle: [a, b, ..., a] where x in deps[y] for consecutive x, y.
    # So if a is a prerequisite of b, then a -> b in the cycle list.
    # We need: for consecutive x, y in cycle, x in prereq[y].

    # Find all nodes that lie on any cycle.
    # A node is on a cycle if it can reach itself via prerequisite edges.
    # prereq[n] = list of prerequisites of n.
    # Edge: p -> n means p is a prerequisite of n, i.e., p in prereq[n].
    # A cycle is a sequence n0, n1, ..., nk=n0 where ni in prereq[ni+1].

    # Find nodes on cycles using SCC or reachability.
    # For simplicity, for each node check if it can reach itself.
    # But we need the smallest node on any cycle.

    # Build adjacency: from node n, edges go to its prerequisites.
    # So from n, we can go to p if p in prereq[n].
    # A cycle: n0 -> n1 -> ... -> n0 where ni+1 in prereq[ni].
    # Wait, the spec says: for consecutive elements x, y, x in deps[y].
    # So x is a prerequisite of y. The cycle is [a, b, c, a] where a in deps[b], b in deps[c], c in deps[a].
    # So from a, the next is b, and a in prereq[b].
    # So the edge direction in the cycle list: a -> b means a is a prereq of b.
    # To traverse: from current node x, next node y must satisfy x in prereq[y].
    # So we need reverse edges: for each node y, the nodes x such that x in prereq[y] are the "predecessors" in cycle traversal.
    # Actually, to go from x to y in the cycle, we need x in prereq[y].
    # So from x, the possible next nodes y are those where x in prereq[y].
    # That means y is a dependent of x (x is a prerequisite of y).

    # Let's build: dependents[p] = sorted list of nodes y where p in prereq[y].
    dependents = {n: [] for n in nodes}
    for n in nodes:
        for p in prereq[n]:
            dependents[p].append(n)
    for n in nodes:
        dependents[n].sort()

    # Find smallest node on any cycle.
    # A node is on a cycle if it can reach itself following dependents edges.
    # From node x, we can go to y if x in prereq[y], i.e., y in dependents[x].

    def on_cycle(start):
        # BFS/DFS from start following dependents edges, see if we can get back to start.
        stack = [start]
        seen = set()
        while stack:
            cur = stack.pop()
            if cur == start and len(seen) > 0:
                return True
            if cur in seen:
                continue
            seen.add(cur)
            for nxt in dependents[cur]:
                if nxt not in seen:
                    stack.append(nxt)
        return False

    # Find smallest node on any cycle.
    min_cycle_node = None
    for n in sorted(nodes):
        if on_cycle(n):
            min_cycle_node = n
            break

    if min_cycle_node is None:
        return None

    # Now build the cycle starting at min_cycle_node.
    # At each step, follow the smallest prerequisite-of edge that stays on a cycle.
    # From current node x, next node y must satisfy x in prereq[y], i.e., y in dependents[x].
    # And y must be on a cycle.
    # Choose the smallest such y.

    # Precompute which nodes are on a cycle.
    on_cycle_set = set()
    for n in nodes:
        if on_cycle(n):
            on_cycle_set.add(n)

    cycle = [min_cycle_node]
    current = min_cycle_node
    while True:
        # From current, find smallest y in dependents[current] that is on a cycle.
        next_node = None
        for y in dependents[current]:
            if y in on_cycle_set:
                next_node = y
                break
        if next_node is None or next_node == min_cycle_node:
            cycle.append(min_cycle_node)
            break
        cycle.append(next_node)
        current = next_node

    return cycle


def order(deps):
    nodes, prereq = _build_graph(deps)
    indeg = {n: len(prereq[n]) for n in nodes}
    # dependents: for each node p, list of nodes n where p in prereq[n]
    dependents = {n: [] for n in nodes}
    for n in nodes:
        for p in prereq[n]:
            dependents[p].append(n)

    ready = [n for n in nodes if indeg[n] == 0]
    heapq.heapify(ready)
    out = []
    while ready:
        n = heapq.heappop(ready)
        out.append(n)
        for u in dependents[n]:
            indeg[u] -= 1
            if indeg[u] == 0:
                heapq.heappush(ready, u)

    if len(out) != len(nodes):
        cycle = _find_cycle(nodes, prereq)
        if cycle is None:
            # Should not happen, but fallback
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
    for k in out:
        out[k].sort()
    return [out[k] for k in sorted(out)]
```