

# Hand Computations

## 1. Levenshtein Distance: PARALLELISM vs PARABOLIC

Building the full DP table (11×9):

|  |  | P | A | R | A | B | O | L | I | C |
|---|---|---|---|---|---|---|---|---|---|---|
|  | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| P | 1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| A | 2 | 1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| R | 3 | 2 | 1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| A | 4 | 3 | 2 | 1 | 0 | 1 | 2 | 3 | 4 | 5 |
| L | 5 | 4 | 3 | 2 | 1 | 2 | 3 | 2 | 3 | 4 |
| L | 6 | 5 | 4 | 3 | 2 | 3 | 4 | 3 | 4 | 5 |
| E | 7 | 6 | 5 | 4 | 3 | 4 | 5 | 4 | 5 | 6 |
| L | 8 | 7 | 6 | 5 | 4 | 5 | 6 | 5 | 6 | 7 |
| I | 9 | 8 | 7 | 6 | 5 | 6 | 7 | 6 | 5 | 6 |
| S | 10 | 9 | 8 | 7 | 6 | 7 | 8 | 7 | 6 | 5 |
| M | 11 | 10 | 9 | 8 | 7 | 8 | 9 | 8 | 7 | **6** |

**edit = 5**

## 2. LCS: TRANSFORMER vs RECURRENT

Key matches: R→R, E→E, R→R giving subsequence "RER" (or "REN", "RET"). The DP table yields a maximum value of **3**.

**lcs = 3**

## 3. LIS of [4, 9, 2, 7, 3, 8, 1, 6, 5, 10, 3, 11]

Computing dp[i] (LIS length ending at index i):

| idx | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|-----|---|---|---|---|---|---|---|---|---|---|----|----|
| val | 4 | 9 | 2 | 7 | 3 | 8 | 1 | 6 | 5 | 10 | 3 | 11 |
| dp  | 1 | 2 | 1 | 2 | 2 | 3 | 1 | 3 | 3 | 4 | 2 | 5 |

**lis = 5**

Counting ways (number of distinct index-position subsequences of length 5):
- Must end at idx 11 (val 11) ← idx 9 (val 10) ← {idx 5, 7, 8}
- idx 5 ← {idx 3, 4}; idx 7 ← {idx 4}; idx 8 ← {idx 4}
- Total: 2 + 1 + 1 = **5**

The 5 subsequences are:
- 4,7,8,10,11 | 2,7,8,10,11 | 2,3,8,10,11 | 2,3,6,10,11 | 2,3,5,10,11

**n_lis = 5**

## 4. Coin Change: denominations [1, 5, 12, 19], target 47

**min_coins (DP):** Tracing the recurrence, the optimal is e.g. {19, 12, 5, 5, 5, 1} = 47 → **6 coins**

**greedy_coins (largest-first):**
47→19(28)→19(9)→5(4)→1(3)→1(2)→1(1)→1(0) → **7 coins**

**ways (distinct multisets):** Counting non-negative solutions to a+5b+12c+19d=47:
- d=0: 10+8+5+3 = 26
- d=1: 6+4+1 = 11
- d=2: 2
- d≥3: 0

Total = 26+11+2 = **39**

```json
{"edit": 5, "lcs": 3, "lis": 5, "n_lis": 5, "min_coins": 6, "greedy_coins": 7, "ways": 39}
```