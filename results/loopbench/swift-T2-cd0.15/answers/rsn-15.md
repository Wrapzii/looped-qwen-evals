

# Hand-Computation Results

## 1. Edit Distance: PARALLELISM → PARABOLIC

Building the 12×10 Levenshtein DP table (rows = PARALLELISM, cols = PARABOLIC):

|   | P | A | R | A | B | O | L | I | C |
|---|---|---|---|---|---|---|---|---|---|
|   | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| P | 1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| A | 2 | 1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| R | 3 | 2 | 1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| A | 4 | 3 | 2 | 1 | 0 | 1 | 2 | 3 | 4 | 5 |
| L | 5 | 4 | 3 | 2 | 1 | 1 | 2 | 1 | 3 | 4 |
| L | 6 | 5 | 4 | 3 | 2 | 2 | 2 | 1 | 2 | 3 |
| E | 7 | 6 | 5 | 4 | 3 | 3 | 3 | 2 | 2 | 3 |
| L | 8 | 7 | 6 | 5 | 4 | 4 | 4 | 2 | 3 | 3 |
| I | 9 | 8 | 7 | 6 | 5 | 5 | 5 | 3 | 2 | 3 |
| S |10 | 9 | 8 | 7 | 6 | 6 | 6 | 4 | 3 | 4 |
| M |11 |10 | 9 | 8 | 7 | 7 | 7 | 5 | 4 | **5** |

**edit = 5**

## 2. LCS: TRANSFORMER vs RECURRENT

Filling the 12×10 LCS table, the bottom-right value is **3** (e.g., subsequence R-E-R).

**lcs = 3**

## 3. LIS of [4,9,2,7,3,8,1,6,5,10,3,11]

Using `lis[i]` = length of longest strictly increasing subsequence starting at index *i*:

| i | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|----|----|----|
| val | 4 | 9 | 2 | 7 | 3 | 8 | 1 | 6 | 5 | 10 | 3 | 11 |
| lis | 5 | 3 | 5 | 4 | 4 | 3 | 4 | 3 | 3 | 2 | 2 | 1 |

Maximum length = **5**. Counting via `count[i]` (number of max-length LIS starting at *i*):
- count[1] = 1 (path: 4→7→8→10→11)
- count[3] = 4 (paths: 2→7→8→10→11, 2→3→8→10→11, 2→3→6→10→11, 2→3→5→10→11)

**lis = 5, n_lis = 5**

## 4. Coin Change: denominations [1,5,12,19], target 47

**min_coins (DP):** Tracing `dp[47] = min(dp[46]+1, dp[42]+1, dp[35]+1, dp[28]+1) = 6`
(achieved by 19+12+5+5+5+1 = 47)

**greedy_coins (largest-first):** 47→19→19→5→1→1→1→1 = **7 coins**

**ways (multisets):** Counting non-negative solutions to `a+5b+12c+19d=47`:
- d=0: 26 solutions
- d=1: 11 solutions
- d=2: 2 solutions

**ways = 39**

```json
{"edit": 5, "lcs": 3, "lis": 5, "n_lis": 5, "min_coins": 6, "greedy_coins": 7, "ways": 39}
```