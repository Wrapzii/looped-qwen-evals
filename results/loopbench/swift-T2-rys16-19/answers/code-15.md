

```python
"""Dependency ordering."""

__all__ = ["CycleError", "order", "levels"]


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__("cycle: " + " -> ".join(map(str, cycle)))
        self.cycle = cycle


def _all_nodes(deps):
    nodes = set(deps.keys())
    for ps in deps.values():
        nodes.update(ps)
    return nodes


def _find_cycle(deps):
    nodes = _all_nodes(deps)
    # Find the smallest node that lies on any cycle.
    # A node lies on a cycle if it can reach itself via prerequisite edges.
    # We do a DFS from each candidate (in sorted order) to check reachability to itself.
    for start in sorted(nodes):
        # DFS from start to see if we can get back to start
        stack = [start]
        visited = set()
        while stack:
            n = stack.pop()
            if n == start and len(visited) > 0:
                # Found a cycle through start; now extract the cycle path
                # We need the actual path, so redo with parent tracking
                parent = {start: None}
                stack2 = [start]
                visited2 = set()
                while stack2:
                    n2 = stack2.pop()
                    if n2 == start and n2 != start or (n2 == start and parent.get(start) is not None):
                        pass
                    if n2 in visited2:
                        if n2 == start:
                            # Extract cycle
                            cycle = [n2]
                            cur = parent.get(n2)
                            while cur != n2:
                                cycle.append(cur)
                                cur = parent.get(cur)
                            cycle.reverse()
                            return cycle
                        continue
                    visited2.add(n2)
                    # Push prerequisites in reverse sorted order so smallest is processed first
                    for p in sorted(deps.get(n2, []), reverse=True):
                        if p not in visited2:
                            parent[p] = n2
                            stack2.append(p)
                continue
            visited.add(n)
            for p in deps.get(n, []):
                if p not in visited:
                    stack.append(p)
    return None


def order(deps):
    nodes = _all_nodes(deps)
    # Build indegree: number of unique prerequisites for each node
    indeg = {n: 0 for n in nodes}
    users = {n: [] for n in nodes}
    for n, ps in deps.items():
        for p in set(ps):
            indeg[n] += 1
            users[p].append(n)

    # Kahn's algorithm with deterministic (sorted) selection
    ready = sorted([n for n in nodes if indeg[n] == 0])
    out = []
    while ready:
        n = ready.pop(0)  # smallest
        out.append(n)
        for u in users.get(n, []):
            indeg[u] -= 1
            if indeg[u] == 0:
                ready.append(u)
                ready.sort()
    if len(out) != len(nodes):
        # Find the actual cycle
        cycle = _find_cycle(deps)
        if cycle is None:
            # Fallback: remaining nodes
            rest = sorted([n for n in nodes if n not in out])
            cycle = rest + [rest[0]] if rest else []
        raise CycleError(cycle)
    return out


def levels(deps):
    nodes = _all_nodes(deps)
    # Compute longest prerequisite chain depth for each node
    # depth(n) = 0 if no prerequisites, else 1 + max(depth(p) for p in prereqs)
    memo = {}
    def depth(n):
        if n in memo:
            return memo[n]
        ps = deps.get(n, [])
        if not ps:
            memo[n] = 0
            return 0
        d = 1 + max(depth(p) for p in ps)
        memo[n] = d
        return d

    for n in nodes:
        depth(n)

    out = {}
    for n in nodes:
        out.setdefault(memo[n], []).append(n)
    # Sort each level list
    for k in out:
        out[k].sort()
    return [out[k] for k in sorted(out)]
```