

Looking at this problem, I need to compute Sprague-Grundy values for single piles, then use XOR for multi-pile positions.

**Computing g(n) for a single pile:**

From pile *n*, moves lead to:
- Pile of size n−1, n−3, or n−4 (removal moves)
- Two piles (a, b) with a+b=n, a≠b (split moves), giving Grundy g(a)⊕g(b)

| n | Removals give | Splits give | g(n) |
|---|---|---|---|
| 0 | – | – | 0 |
| 1 | {0} | – | 1 |
| 2 | {1} | – | 0 |
| 3 | {0,0} | {1} | 2 |
| 4 | {2,1,0} | {3} | 4 |
| 5 | {4,0,1} | {5,2} | 3 |
| 6 | {3,2,0} | {2,4} | 1 |
| 7 | {1,4,2} | {0,3,6} | 5 |
| 8 | {5,3,4} | {4,1} | 0 |
| 9 | {0,1,3} | {1,5,3,7} | 2 |
| 10 | {2,5,1} | {3,0,7,5} | 4 |
| 11 | {4,0,5} | {5,2,1} | 3 |
| 12 | {3,2,0} | {2,4,0,6} | **1** |
| 13 | {1,4,2} | {0,3,6,4} | 5 |

**Evaluating each position (XOR of pile Grundy values):**

- **p7**: g(7) = 5 ≠ 0 → **first**
- **p10**: g(10) = 4 ≠ 0 → **first**
- **p5_6**: g(5)⊕g(6) = 3⊕1 = 2 ≠ 0 → **first**
- **p8_9_11**: g(8)⊕g(9)⊕g(11) = 0⊕2⊕3 = 1 ≠ 0 → **first**
- **p2_2_13**: g(2)⊕g(2)⊕g(13) = 0⊕0⊕5 = 5 ≠ 0 → **first**
- **grundy12**: g(12) = **1**

```json
{"p7": "first", "p10": "first", "p5_6": "first", "p8_9_11": "first", "p2_2_13": "first", "grundy12": 1}
```