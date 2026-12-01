

# Hand Computations

## 1. Levenshtein Distance: PARALLELISM vs PARABOLIC

Building the full (12×10) DP table (rows = PARALLELISM, cols = PARABOLIC):

|  |  | P | A | R | A | B | O | L | I | C |
|---|---|---|---|---|---|---|---|---|---|---|
|  | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| P | 1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| A | 2 | 1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| R | 3 | 2 | 1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| A | 4 | 3 | 2 | 1 | 0 | 1 | 2 | 3 | 4 | 5 |
| L | 5 | 4 | 3 | 2 | 1 | 2 | 3 | **2** | 3 | 4 |
| L | 6 | 5 | 4 | 3 | 2 | 3 | 3 | **3** | 3 | 4 |
| E | 7 | 6 | 5 | 4 | 3 | 4 | 4 | 4 | 4 | 5 |
| L | 8 | 7 | 6 | 5 | 4 | 5 | 5 | **4** | 5 | 5 |
| I | 9 | 8 | 7 | 6 | 5 | 6 | 5 | 5 | **4** | 5 |
| S | 10 | 9 | 8 | 7 | 6 | 6 | 6 | 5 | 5 | 6 |
| M | 11 | 10 | 9 | 8 | 7 | 7 | 6 | 6 | 6 | **7** |

**edit = 7**

## 2. LCS: TRANSFORMER vs RECURRENT

Filling the DP table (matching R→E→N or R→E→R gives length 3; no 4-character common subsequence exists because T is at position 1 in TRANSFORMER but position 9 in RECURRENT):

**lcs = 3** (e.g., "RER": R(2),E(10),R(11) in TRANSFORMER; R(1),E(2),R(5) in RECURRENT)

## 3. LIS of [4, 9, 2, 7, 3, 8, 1, 6, 5, 10, 3, 11]

Computing dp[i] = LIS length starting at index i (backwards):

| i | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| val | 4 | 9 | 2 | 7 | 3 | 8 | 1 | 6 | 5 | 10 | 3 | 11 |
| dp | 5 | 3 | 5 | 4 | 4 | 3 | 4 | 3 | 3 | 2 | 2 | 1 |

Maximum = **5**. Tracing all optimal index paths:
- (0,3,5,9,11): 4,7,8,10,11
- (2,3,5,9,11): 2,7,8,10,11
- (2,4,5,9,11): 2,3,8,10,11
- (2,4,7,9,11): 2,3,6,10,11
- (2,4,8,9,11): 2,3,5,10,11

**lis = 5, n_lis = 5**

## 4. Coin Change: denominations [1, 5, 12, 19], target 47

**min_coins (DP):** dp[47] = min(dp[46]+1, dp[42]+1, dp[35]+1, dp[28]+1) = min(6,6,6,6) = **6**
(achieved by 12+12+12+5+5+1 = 47)

**greedy_coins (largest-first):** 47→2×19=38, rem 9→1×5=5, rem 4→4×1=4. Total: 2+1+4 = **7**

**ways (multisets):** Count non-negative solutions to a+5b+12c+19d=47:
- d=0: 10+8+5+3 = 26
- d=1: 6+4+1 = 11
- d=2: 2
- d≥3: 0

Total = **39**

```json
{"edit": 7, "lcs": 3, "lis": 5, "n_lis": 5, "min_coins": 6, "greedy_coins": 7, "ways": 39}
```