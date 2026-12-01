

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

    def _dijkstra(self, src, need_prev=True):
        adj = self.adj
        inf = float("inf")
        dist = dict.fromkeys(adj, inf)
        prev = {}
        dist[src] = 0

        if src not in adj:
            return dist, prev

        heap = [(0, src)]
        heappush = heapq.heappush
        heappop = heapq.heappop

        if need_prev:
            while heap:
                d, u = heappop(heap)
                if d != dist[u]:
                    continue

                for v, w in adj[u]:
                    nd = d + w
                    old = dist[v]

                    if nd < old:
                        dist[v] = nd
                        prev[v] = u
                        heappush(heap, (nd, v))
                    elif nd == old and v in prev and u < prev[v]:
                        prev[v] = u
        else:
            while heap:
                d, u = heappop(heap)
                if d != dist[u]:
                    continue

                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        heappush(heap, (nd, v))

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
        dist, _ = self._dijkstra(src, False)
        result = [n for n, d in dist.items() if d <= budget]
        result.sort()
        return result
```