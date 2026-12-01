You maintain the Python module `routes.py` shown below.

## Change request

`shortest_path` and `within_budget` are correct but O(V^2) with list scans; production graphs have 100,000
nodes and 300,000 edges. Make both fast (each call well under 2 seconds in CPython on such graphs) with identical
results, including the tie-breaking rule documented in `shortest_path` and the return types.

## Current `routes.py`

```python
"""Weighted directed graph routing."""

__all__ = ["Graph"]


class Graph:
    def __init__(self):
        self.adj = {}

    def add_edge(self, u, v, w):
        if w < 0:
            raise ValueError("negative weight")
        self.adj.setdefault(u, []).append((v, w))
        self.adj.setdefault(v, [])

    def nodes(self):
        return list(self.adj)

    def _dijkstra(self, src):
        dist = {n: float("inf") for n in self.adj}
        prev = {}
        dist[src] = 0
        todo = list(self.adj)
        while todo:
            u = min(todo, key=lambda n: (dist[n], n))
            todo.remove(u)
            if dist[u] == float("inf"):
                break
            for v, w in self.adj[u]:
                nd = dist[u] + w
                if nd < dist[v] or (nd == dist[v] and v in prev and u < prev[v]):
                    dist[v] = nd
                    prev[v] = u
        return dist, prev

    def shortest_path(self, src, dst):
        """(distance, [src, ..., dst]) or (None, []) if unreachable.
        Among equal-length paths, each node's predecessor is the smallest possible node id."""
        if src not in self.adj or dst not in self.adj:
            raise KeyError("unknown node")
        dist, prev = self._dijkstra(src)
        if dist[dst] == float("inf"):
            return None, []
        path = [dst]
        while path[-1] != src:
            path.append(prev[path[-1]])
        return dist[dst], path[::-1]

    def within_budget(self, src, budget):
        """Sorted list of nodes whose distance from src is <= budget."""
        dist, _ = self._dijkstra(src)
        return sorted(n for n, d in dist.items() if d <= budget)
```

## What to return

Return the COMPLETE updated `routes.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import routes`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.