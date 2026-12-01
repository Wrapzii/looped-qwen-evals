

```python
"""Weighted directed graph routing."""

import heapq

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

    def _dijkstra(self, src, budget=None, stop_at=None):
        """Run Dijkstra from src using a binary heap.

        Returns (dist, prev). If budget is not None, stops early once the
        smallest pending distance exceeds budget. If stop_at is not None,
        stops early once stop_at is finalized (popped with its final distance).
        """
        dist = {n: float("inf") for n in self.adj}
        prev = {}
        dist[src] = 0
        heap = [(0, src)]
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            if budget is not None and d > budget:
                break
            if stop_at is not None and u == stop_at:
                break
            for v, w in self.adj[u]:
                nd = d + w
                if nd < dist[v] or (nd == dist[v] and v in prev and u < prev[v]):
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(heap, (nd, v))
        return dist, prev

    def shortest_path(self, src, dst):
        """(distance, [src, ..., dst]) or (None, []) if unreachable.
        Among equal-length paths, each node's predecessor is the smallest possible node id."""
        if src not in self.adj or dst not in self.adj:
            raise KeyError("unknown node")
        dist, prev = self._dijkstra(src, stop_at=dst)
        if dist[dst] == float("inf"):
            return None, []
        path = [dst]
        while path[-1] != src:
            path.append(prev[path[-1]])
        return dist[dst], path[::-1]

    def within_budget(self, src, budget):
        """Sorted list of nodes whose distance from src is <= budget."""
        dist, _ = self._dijkstra(src, budget=budget)
        return sorted(n for n, d in dist.items() if d <= budget)
```