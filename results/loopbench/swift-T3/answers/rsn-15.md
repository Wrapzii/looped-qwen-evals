

# Hand-Computation

## 1. Edit Distance: PARALLELISM vs PARABOLIC

Building the 12×10 Levenshtein table (rows = PARALLELISM, cols = PARABOLIC):

|   | P | A | R | A | B | O | L | I | C |
|---|---|---|---|---|---|---|---|---|---|
|   | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| P | 1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| A | 2 | 1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| R | 3 | 2 | 1 | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| A | 4 | 3 | 2 | 1 | 0 | 1 | 2 | 3 | 4 | 5 |
| L | 5 | 4 | 3 | 2 | 1 | 1 | 2 | 2 | 3 | 4 |
| L | 6 | 5 | 4 | 3 | 2 | 2 | 2 | 2 | 3 | 4 |
| E | 7 | 6 | 5 | 4 | 3 | 3 | 3 | 3 | 3 | 4 |
| L | 8 | 7 | 6 | 5 | 4 | 4 | 4 | 3 | 4 | 4 |
| I | 9 | 8 | 7 | 6 | 5 | 5 | 5 | 4 | 3 | 4 |
| S |10 | 9 | 8 | 7 | 6 | 6 | 6 | 5 | 4 | 4 |
| M |11 |10 | 9 | 8 | 7 | 7 | 7 | 6 | 5 | **5** |

**edit = 5**

## 2. LCS: TRANSFORMER vs RECURRENT

Filling the DP table (match → diagonal+1, else max of up/left), the bottom-right value is **3** (e.g., subsequence R-E-R).

**lcs = 3**

## 3. LIS of [4,9,2,7,3,8,1,6,5,10,3,11]

Using `dp[i]` = length of longest strictly-increasing subsequence *starting* at index i, and `count[i]` = number of such subsequences:

| idx | val | dp | count |
|-----|-----|----|-------|
| 0 | 4 | 5 | 1 |
| 1 | 9 | 3 | 1 |
| 2 | 2 | 5 | 4 |
| 3 | 7 | 4 | 1 |
| 4 | 3 | 4 | 3 |
| 5 | 8 | 3 | 1 |
| 6 | 1 | 4 | 3 |
| 7 | 6 | 3 | 1 |
| 8 | 5 | 3 | 1 |
| 9 |10 | 2 | 1 |
|10 | 3 | 2 | 1 |
|11 |11 | 1 | 1 |

Max length = 5 (at indices 0 and 2). Total count = 1 + 4 = **5**.

The 5 subsequences are:
- 4,7,8,10,11
- 2,7,8,10,11
- 2,3,8,10,11
- 2,3,6,10,11
- 2,3,5,10,11

**lis = 5, n_lis = 5**

## 4. Coin Change: denominations [1,5,12,19], target 47

**min_coins (DP):** Computing `dp[i] = min(dp[i−c]+1)` for all coins c ≤ i:
- dp[47] = min(dp[46]+1, dp[42]+1, dp[35]+1, dp[28]+1) = min(6,6,6,6) = **6**

(Valid 6-coin solutions: 3×12+2×5+1×1 = 47, or 1×19+1×12+3×5+1×1 = 47)

**greedy_coins (largest-first):**
47 → 2×19 (rem 9) → 0×12 → 1×5 (rem 4) → 4×1 → **7 coins**

**ways (distinct multisets):** Count non-negative solutions to 19a+12b+5c+d=47:
- a=0: b=0→10, b=1→8, b=2→5, b=3→3 → 26
- a=1: b=0→6, b=1→4, b=2→1 → 11
- a=2: b=0→2 → 2

Total = 26+11+2 = **39**

```json
{"edit": 5, "lcs": 3, "lis": 5, "n_lis": 5, "min_coins": 6, "greedy_coins": 7, "ways": 39}
```