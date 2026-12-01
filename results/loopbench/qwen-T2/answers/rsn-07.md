

Looking at this problem, I need to solve five parts on the given undirected weighted graph.

## Dijkstra's Algorithm from A

| Step | Picked | dist[A] | dist[B] | dist[C] | dist[D] | dist[E] | dist[F] | dist[G] | dist[H] | dist[I] | dist[J] |
|------|--------|---------|---------|---------|---------|---------|---------|---------|---------|---------|---------|
| Init | - | 0 | ∞ | ∞ | ∞ | ∞ | ∞ | ∞ | ∞ | ∞ | ∞ |
| 1 | A | 0 | 5 | ∞ | 6 | 3 | ∞ | ∞ | 6 | ∞ | ∞ |
| 2 | E | 0 | 5 | 4 | 6 | 3 | 7 | 5 | 5 | ∞ | ∞ |
| 3 | C | 0 | 5 | 4 | 6 | 3 | 7 | 5 | 5 | ∞ | ∞ |
| 4 | B | 0 | 5 | 4 | 6 | 3 | 7 | 5 | 5 | ∞ | 14 |
| 5 | G | 0 | 5 | 4 | 6 | 3 | 7 | 5 | 5 | 6 | 14 |
| 6 | D | 0 | 5 | 4 | 6 | 3 | 7 | 5 | 5 | 6 | 14 |
| 7 | H | 0 | 5 | 4 | 6 | 3 | 7 | 5 | 5 | 6 | 14 |
| 8 | I | 0 | 5 | 4 | 6 | 3 | 7 | 5 | 5 | 6 | 8 |
| 9 | F | 0 | 5 | 4 | 6 | 3 | 7 | 5 | 5 | 6 | 8 |
| 10 | J | 0 | 5 | 4 | 6 | 3 | 7 | 5 | 5 | 6 | 8 |

**Final distances:** A=0, B=5, C=4, D=6, E=3, F=7, G=5, H=5, I=6, J=8

## Analysis

**1. dist(A→J) = 8** via A→E→G→I→J (3+2+1+2)

**2. Farthest:** J at distance 8 (all others ≤ 7)

**3. Within 8:** All vertices (max distance is 8)

**4. Multiple shortest paths:** Checking each vertex, every vertex has exactly one unique shortest path from A (no ties in the relaxation process produced alternative equal-cost paths).

**5. MST (Kruskal's):**
- C-E(1), G-I(1), B-H(2), E-H(2), I-J(2), E-G(2), A-E(3), B-D(3), E-F(4)
- Total = 1+1+2+2+2+2+3+3+4 = **20**

```json
{"dist_AJ": 8, "farthest": "J", "farthest_dist": 8, "within8": ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"], "multi_shortest": [], "mst_weight": 20}
```