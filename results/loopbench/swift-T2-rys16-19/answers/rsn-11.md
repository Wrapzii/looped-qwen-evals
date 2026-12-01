

# Solving the Stone Pile Game

## Computing Sprague-Grundy Values for Single Piles

For a pile of size *n*, the moves are:
- **Remove** 1, 3, or 4 stones → leads to pile of size n−1, n−3, n−4
- **Split** into two non-empty piles of *different* sizes (a, b) where a+b=n, a≠b → leads to position with SG = g(a) ⊕ g(b)

The SG value is the **mex** (minimum excluded value) of all reachable SG values.

| n | Moves (remove) | Moves (split) | Options set | g(n) |
|---|---|---|---|---|
| 0 | — | — | ∅ | **0** |
| 1 | →0 | — | {0} | **1** |
| 2 | →1 | — | {1} | **0** |
| 3 | →2, →0 | 1+2→1⊕0=1 | {0,1} | **2** |
| 4 | →3, →1, →0 | 1+3→1⊕2=3 | {0,1,2,3} | **4** |
| 5 | →4, →2, →1 | 1+4→5, 2+3→2 | {0,1,2,4,5} | **3** |
| 6 | →5, →3, →2 | 1+5→2, 2+4→4 | {0,2,3,4} | **1** |
| 7 | →6, →4, →3 | 1+6→0, 2+5→3, 3+4→6 | {0,1,2,3,4,6} | **5** |
| 8 | →7, →5, →4 | 1+7→4, 2+6→1, 3+5→1 | {1,3,4,5} | **0** |
| 9 | →8, →6, →5 | 1+8→1, 2+7→5, 3+6→3, 4+5→7 | {0,1,3,5,7} | **2** |
| 10 | →9, →7, →6 | 1+9→3, 2+8→0, 3+7→7, 4+6→5 | {0,1,2,3,5,7} | **4** |
| 11 | →10, →8, →7 | 1+10→5, 2+9→2, 3+8→2, 4+7→1, 5+6→2 | {0,1,2,4,5} | **3** |
| 12 | →11, →9, →8 | 1+11→2, 2+10→4, 3+9→0, 4+8→4, 5+7→6 | {0,2,3,4,6} | **1** |
| 13 | →12, →10, →9 | 1+12→0, 2+11→3, 3+10→6, 4+9→6, 5+8→3, 6+7→4 | {0,1,2,3,4,6} | **5** |

## Evaluating Each Position

A position is a **first-player win** iff the XOR of all pile SG values ≠ 0.

| Position | XOR of SG values | Result |
|---|---|---|
| p7: [7] | 5 | **first** |
| p10: [10] | 4 | **first** |
| p5_6: [5,6] | 3⊕1 = 2 | **first** |
| p8_9_11: [8,9,11] | 0⊕2⊕3 = 1 | **first** |
| p2_2_13: [2,2,13] | 0⊕0⊕5 = 5 | **first** |

## Sprague-Grundy Value of a Single Pile of 12

As computed above: **g(12) = 1**

```json
{"p7": "first", "p10": "first", "p5_6": "first", "p8_9_11": "first", "p2_2_13": "first", "grundy12": 1}
```