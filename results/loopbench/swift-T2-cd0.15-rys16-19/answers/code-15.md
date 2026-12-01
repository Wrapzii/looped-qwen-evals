

```python
"""Dependency ordering."""

__all__ = ["CycleError", "order", "levels"]


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__("cycle: " + " -> ".join(map(str, cycle)))
        self.cycle = cycle


def _can_reach(src, target, deps, remaining):
    """Check if src can reach target following prerequisite edges within remaining."""
    stack = list(deps.get(src, []))
    seen = set()
    while stack:
        n = stack.pop()
        if n == target:
            return True
        if n in seen or n not in remaining:
            continue
        seen.add(n)
        stack.extend(deps.get(n, []))
    return False


def _find_cycle(deps, remaining):
    """Find a cycle starting at the smallest node on any cycle."""
    # Find the smallest node that lies on a cycle
    start = None
    for n in sorted(remaining):
        if _can_reach(n, n, deps, remaining):
            start = n
            break
    if start is None:
        return list(remaining)

    # Build the cycle: from start, follow the smallest prerequisite edge
    # that stays on a cycle (i.e., can reach start)
    cycle = [start]
    current = start
    while True:
        next_node = None
        for p in sorted(deps.get(current, [])):
            if p not in remaining:
                continue
            if _can_reach(p, start, deps, remaining):
                next_node = p
                break
        if next_node is None:
            break
        if next_node == start:
            cycle.append(start)
            break
        cycle.append(next_node)
        current = next_node

    return cycle


def order(deps):
    # Build the full node set: nodes in deps keys + nodes appearing as prerequisites
    nodes = set(deps.keys())
    for ps in deps.values():
        nodes.update(ps)

    # Deduplicate prerequisites per node
    deps_set = {n: set(ps) for n, ps in deps.items()}

    # Compute in-degree (number of prerequisites) for every node
    indeg = {n: len(deps_set.get(n, set())) for n in nodes}

    # Build reverse adjacency: for each prerequisite, which nodes depend on it
    users = {}
    for n, ps in deps_set.items():
        for p in ps:
            users.setdefault(p, []).append(n)

    # Use a sorted list as a min-heap for deterministic smallest-first selection
    import heapq
    ready = [n for n in nodes if indeg[n] == 0]
    heapq.heapify(ready)

    out = []
    while ready:
        n = heapq.heappop(ready)
        out.append(n)
        for u in users.get(n, []):
            indeg[u] -= 1
            if indeg[u] == 0:
                heapq.heappush(ready, u)

    if len(out) != len(nodes):
        remaining = {n for n in nodes if n not in set(out)}
        cycle = _find_cycle(deps_set, remaining)
        raise CycleError(cycle)

    return out


def levels(deps):
    nodes = set(deps.keys())
    for ps in deps.values():
        nodes.update(ps)

    deps_set = {n: set(ps) for n, ps in deps.items()}

    # Compute level (longest prerequisite chain depth) for each node
    lvl = {}
    for n in order(deps):
        prereqs = deps_set.get(n, set())
        if prereqs:
            lvl[n] = 1 + max(lvl[p] for p in prereqs)
        else:
            lvl[n] = 0

    out = {}
    for n, l in lvl.items():
        out.setdefault(l, []).append(n)

    result = []
    for k in sorted(out):
        result.append(sorted(out[k]))
    return result
```