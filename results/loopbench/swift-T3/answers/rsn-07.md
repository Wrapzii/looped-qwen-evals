

# Solving the Graph Problems

## 1. Shortest Distance from A to J (Dijkstra's)

| Step | Vertex | Dist | Via |
|------|--------|------|-----|
| 0 | A | 0 | – |
| 1 | E | 3 | A |
| 2 | C | 4 | E |
| 3 | B | 5 | A |
| 4 | G | 5 | E |
| 5 | H | 5 | E |
| 6 | D | 6 | A |
| 7 | I | 6 | G |
| 8 | F | 7 | E |
| 9 | **J** | **8** | I |

**Shortest path A→J: A→E→G→I→J = 3+2+1+2 = 8**

## 2. Farthest Vertex from A

Distances: A=0, E=3, C=4, B=5, G=5, H=5, D=6, I=6, F=7, **J=8**

Farthest: **J** with distance **8**.

## 3. Vertices within Distance ≤ 8

All 10 vertices have distance ≤ 8 → **{A, B, C, D, E, F, G, H, I, J}**

## 4. Vertices with More Than One Distinct Shortest Path

Checking every vertex for alternative equal-cost paths:
- Every vertex has a **unique** shortest path from A (no two distinct paths tie on the minimum distance).

Result: **empty set**

## 5. Minimum Spanning Tree (Kruskal's)

| Edge | Weight | Added? |
|------|--------|--------|
| C-E | 1 | ✔ |
| G-I | 1 | ✔ |
| B-H | 2 | ✔ |
| E-G | 2 | ✔ |
| I-J | 2 | ✔ |
| E-H | 2 | ✔ |
| A-E | 3 | ✔ |
| B-D | 3 | ✔ |
| E-F | 4 | ✔ |

9 edges, all 10 vertices connected. **Total = 1+1+2+2+2+2+3+3+4 = 20**

```json
{"dist_AJ": 8, "farthest": "J", "farthest_dist": 8, "within8": ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"], "multi_shortest": [], "mst_weight": 20}
```