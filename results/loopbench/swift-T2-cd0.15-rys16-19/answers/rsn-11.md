

Looking at this impartial combinatorial game, I need to compute Sprague-Grundy values for single piles, then XOR them for multi-pile positions.

**Computing SG values for single piles:**

| n | Moves (remove 1,3,4 / split into different sizes) | Reachable SG values | SG(n) |
|---|---|---|---|
| 0 | — | {} | 0 |
| 1 | remove 1→0 | {0} | 1 |
| 2 | remove 1→1 | {1} | 0 |
| 3 | remove 1→2, remove 3→0, split (1,2) | {0,0,1} | 2 |
| 4 | remove 1→3, 3→1, 4→0, split (1,3) | {2,1,0,3} | 4 |
| 5 | remove 1→4, 3→2, 4→1, split (1,4),(2,3) | {4,0,1,5,2} | 3 |
| 6 | remove 1→5, 3→3, 4→2, split (1,5),(2,4) | {3,2,0,2,4} | 1 |
| 7 | remove 1→6, 3→4, 4→3, split (1,6),(2,5),(3,4) | {1,4,2,0,3,6} | 5 |
| 8 | remove 1→7, 3→5, 4→4, split (1,7),(2,6),(3,5) | {5,3,4,4,1,1} | **0** |
| 9 | remove 1→8, 3→6, 4→5, split (1,8),(2,7),(3,6),(4,5) | {0,1,3,1,5,3,7} | 2 |
| 10 | remove 1→9, 3→7, 4→6, split (1,9),(2,8),(3,7),(4,6) | {2,5,1,3,0,7,5} | 4 |
| 11 | remove 1→10, 3→8, 4→7, split (1,10),(2,9),(3,8),(4,7),(5,6) | {4,0,5,5,2,2,1,2} | 3 |
| 12 | remove 1→11, 3→9, 4→8, split (1,11),(2,10),(3,9),(4,8),(5,7) | {3,2,0,2,4,0,4,6} | **1** |
| 13 | remove 1→12, 3→10, 4→9, split (1,12),(2,11),(3,10),(4,9),(5,8),(6,7) | {1,4,2,0,3,6,6,3,4} | 5 |

**Evaluating each position (XOR of pile SG values):**

- **p7 [7]:** SG = 5 ≠ 0 → **first**
- **p10 [10]:** SG = 4 ≠ 0 → **first**
- **p5_6 [5,6]:** SG = 3⊕1 = 2 ≠ 0 → **first**
- **p8_9_11 [8,9,11]:** SG = 0⊕2⊕3 = 1 ≠ 0 → **first**
- **p2_2_13 [2,2,13]:** SG = 0⊕0⊕5 = 5 ≠ 0 → **first**
- **grundy12:** SG(12) = **1**

```json
{"p7": "first", "p10": "first", "p5_6": "first", "p8_9_11": "first", "p2_2_13": "first", "grundy12": 1}
```