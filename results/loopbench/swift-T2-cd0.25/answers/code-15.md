

```python
"""Dependency ordering."""

import heapq

__all__ = ["CycleError", "order", "levels"]


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__("cycle: " + " -> ".join(map(str, cycle)))
        self.cycle = cycle


def _all_nodes(deps):
    nodes = set(deps.keys())
    for ps in deps.values():
        for p in ps:
            nodes.add(p)
    return nodes


def _find_cycle(deps, nodes):
    """Find a cycle starting at the smallest node on any cycle.

    Returns a list [a, b, ..., a] where for consecutive x, y: x in deps[y].
    """
    # Identify nodes that lie on some cycle.
    # A node is on a cycle if it can reach itself via prerequisite edges.
    # Build reverse adjacency: for each node y, deps[y] are its prerequisites.
    # Edge direction: y depends on p means p is a prerequisite of y.
    # For cycle detection: x in deps[y] means there's an edge y -> x (y depends on x).
    # A cycle is a sequence a, b, c, ..., a where a in deps[b], b in deps[c], etc.
    # So following "prerequisite-of" edges: from y we go to each p in deps[y].

    # Find all nodes that are on some cycle.
    # Use the approach: for each node, check if it can reach itself.
    # To be efficient, first find the set of nodes that can reach a cycle.

    # Build adjacency: adj[y] = list of prerequisites of y (i.e., edges y -> p)
    adj = {n: list(set(deps.get(n, []))) for n in nodes}

    # Find nodes on cycles using the approach of repeatedly removing
    # nodes with no incoming edges in the "depends on" graph.
    # Actually, let's use: a node is on a cycle if it's in a strongly connected
    # component of size > 1, or it has a self-loop.

    # Simpler: use the "peeling" approach.
    # Compute in-degree in the graph where edge y -> p means y depends on p.
    # A node on a cycle will never be peeled.

    # in_degree[p] = number of nodes that depend on p (i.e., p is a prerequisite of them)
    # Wait, let's think about this differently.
    # Edge: y -> p (y depends on p). 
    # in_degree[p] = number of y such that p in deps[y]
    # out_degree[y] = number of p in deps[y]
    
    # Nodes on a cycle: after repeatedly removing nodes with in_degree 0 
    # (nodes that no one depends on... wait that's not right either).
    
    # Let me reconsider. In the dependency graph:
    # - Edge from y to p means "y depends on p" or "p is a prerequisite of y"
    # - For topological sort, we want to process prerequisites first.
    # - A cycle means: a depends on b, b depends on c, c depends on a.
    #   i.e., a in deps[b], b in deps[c], c in deps[a].
    
    # For cycle detection, let's use the standard approach:
    # Compute in-degree where in_degree[n] = number of prerequisites of n = len(deps[n])
    # Then peel nodes with in_degree 0. Remaining nodes are on or can reach cycles.
    # But we need nodes ON cycles specifically.
    
    # Better approach: 
    # 1. Find all nodes that are part of any cycle using Tarjan's SCC or by peeling.
    # 2. The smallest such node is our start.
    # 3. From there, follow the smallest prerequisite edge that stays on a cycle.

    # Let's use the peeling approach to find nodes on cycles:
    # in_degree[n] = number of prerequisites of n
    # Peel nodes with in_degree 0. After peeling, remaining nodes are those 
    # that are on cycles OR depend on cycles. 
    # To get only nodes ON cycles, we can also peel from the other side:
    # out_degree[n] = number of nodes that have n as a prerequisite
    # Peel nodes with out_degree 0 from the remaining set.
    # What remains are nodes on cycles.

    in_degree = {n: len(adj[n]) for n in nodes}
    # adj[n] = prerequisites of n, so in_degree[n] = number of prerequisites of n
    
    # out_degree[n] = number of nodes m such that n in deps[m]
    out_degree = {n: 0 for n in nodes}
    for n in nodes:
        for p in adj[n]:
            if p in out_degree:
                out_degree[p] += 1

    # First peel: remove nodes with in_degree 0 (no prerequisites)
    from collections import deque
    queue = deque([n for n in nodes if in_degree[n] == 0])
    while queue:
        n = queue.popleft()
        for p in adj[n]:
            in_degree[p] -= 1
            if in_degree[p] == 0:
                queue.append(p)
    
    # Nodes with in_degree > 0 are on or can reach a cycle.
    # Now peel from the other side: remove nodes with out_degree 0 among remaining.
    remaining = {n for n in nodes if in_degree[n] > 0}
    queue = deque([n for n in remaining if out_degree[n] == 0])
    while queue:
        n = queue.popleft()
        remaining.discard(n)
        for p in adj[n]:
            if p in remaining:
                out_degree[p] -= 1
                if out_degree[p] == 0:
                    queue.append(p)
    
    if not remaining:
        return None  # No cycle
    
    # The smallest node on any cycle:
    start = min(remaining)
    
    # Now follow from start, at each step taking the smallest prerequisite 
    # that is also in 'remaining' (i.e., stays on a cycle).
    cycle = [start]
    current = start
    while True:
        # Find the smallest prerequisite of current that is in remaining
        candidates = [p for p in adj[current] if p in remaining]
        if not candidates:
            # Should not happen if current is on a cycle
            break
        nxt = min(candidates)
        if nxt == start:
            cycle.append(start)
            break
        cycle.append(nxt)
        current = nxt
    
    return cycle


def order(deps):
    nodes = _all_nodes(deps)
    indeg = {n: len(set(deps.get(n, []))) for n in nodes}
    users = {n: [] for n in nodes}
    for n, ps in deps.items():
        for p in set(ps):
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
        cycle = _find_cycle(deps, nodes)
        if cycle is None:
            # Should not happen, but fallback
            rest = sorted(n for n in nodes if n not in set(out))
            raise CycleError(rest + [rest[0]] if rest else [])
        raise CycleError(cycle)
    return out


def levels(deps):
    nodes = _all_nodes(deps)
    order_list = order(deps)
    lvl = {}
    for n in order_list:
        ps = [p for p in deps.get(n, []) if p in nodes]
        lvl[n] = 1 + max((lvl[p] for p in ps), default=-1)
    out = {}
    for n, l in lvl.items():
        out.setdefault(l, []).append(n)
    result = []
    for k in sorted(out):
        result.append(sorted(out[k]))
    return result
```