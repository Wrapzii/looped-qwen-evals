

```python
"""Dependency ordering."""

import heapq

__all__ = ["CycleError", "order", "levels"]


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__("cycle: " + " -> ".join(map(str, cycle)))
        self.cycle = cycle


def _all_deps(deps):
    """Normalize deps so every node (including prerequisite-only nodes) is a key."""
    all_deps = {}
    for n, ps in deps.items():
        all_deps[n] = list(ps)
    for n, ps in deps.items():
        for p in ps:
            if p not in all_deps:
                all_deps[p] = []
    return all_deps


def _find_cycle(deps):
    """Find a cycle starting at the smallest node on any cycle.

    Returns a list [a, b, ..., a] where for consecutive x, y: x in deps[y].
    """
    all_deps = _all_deps(deps)
    all_nodes = set(all_deps.keys())

    # Find all nodes that lie on any cycle using iterative DFS with coloring.
    # white = unvisited, gray = in current path, black = done
    color = {n: 0 for n in all_nodes}  # 0=white, 1=gray, 2=black
    on_cycle = set()

    for start in sorted(all_nodes):
        if color[start] != 0:
            continue
        # Iterative DFS
        stack = [(start, iter(sorted(all_deps.get(start, []))))]
        color[start] = 1
        path = [start]

        while stack:
            node, it = stack[-1]
            advanced = False
            for nxt in it:
                if color[nxt] == 0:
                    color[nxt] = 1
                    path.append(nxt)
                    stack.append((nxt, iter(sorted(all_deps.get(nxt, [])))))
                    advanced = True
                    break
                elif color[nxt] == 1:
                    # Found a back edge: nxt is on a cycle
                    # Extract the cycle from path
                    idx = path.index(nxt)
                    for n in path[idx:]:
                        on_cycle.add(n)
            if not advanced:
                color[node] = 2
                stack.pop()
                path.pop()

    if not on_cycle:
        return None

    # Start at the smallest node on any cycle
    start = min(on_cycle)

    # Follow smallest prerequisite edge that stays on a cycle
    cycle = [start]
    current = start
    while True:
        # Find the smallest prerequisite of current that is on a cycle
        candidates = [p for p in all_deps.get(current, []) if p in on_cycle]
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
    all_deps = _all_deps(deps)
    indeg = {n: len(set(ps)) for n, ps in all_deps.items()}
    users = {}
    for n, ps in all_deps.items():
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
        cycle = _find_cycle(deps)
        if cycle is None:
            # Should not happen, but fallback
            rest = sorted(n for n in indeg if n not in out)
            raise CycleError(rest)
        raise CycleError(cycle)
    return out


def levels(deps):
    all_deps = _all_deps(deps)
    lvl = {}
    for n in order(deps):
        lvl[n] = 1 + max((lvl[p] for p in all_deps.get(n, [])), default=-1)
    out = {}
    for n, l in lvl.items():
        out.setdefault(l, []).append(n)
    return [sorted(out[k]) for k in sorted(out)]
```