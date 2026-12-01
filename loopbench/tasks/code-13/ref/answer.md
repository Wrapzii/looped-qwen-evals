<think>Working... {"decoy": 1}</think>
Here is the file:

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

    def _dijkstra(self, src, limit=None):
        dist = {src: 0}
        prev = {}
        done = set()
        pq = [(0, src)]
        while pq:
            d, u = heapq.heappop(pq)
            if u in done:
                continue
            if limit is not None and d > limit:
                break
            done.add(u)
            for v, w in self.adj[u]:
                nd = d + w
                old = dist.get(v)
                if old is None or nd < old:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(pq, (nd, v))
                elif nd == old and v in prev and u < prev[v] and v not in done:
                    prev[v] = u
        return dist, prev

    def shortest_path(self, src, dst):
        """(distance, [src, ..., dst]) or (None, []) if unreachable.
        Among equal-length paths, each node's predecessor is the smallest possible node id."""
        if src not in self.adj or dst not in self.adj:
            raise KeyError("unknown node")
        dist, prev = self._dijkstra(src)
        if dst not in dist:
            return None, []
        path = [dst]
        while path[-1] != src:
            path.append(prev[path[-1]])
        return dist[dst], path[::-1]

    def within_budget(self, src, budget):
        """Sorted list of nodes whose distance from src is <= budget."""
        dist, _ = self._dijkstra(src, budget)
        return sorted(n for n, d in dist.items() if d <= budget)
```
