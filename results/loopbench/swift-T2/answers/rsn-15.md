

# Hand-Computation Results

## 1. Levenshtein Distance: PARALLELISM → PARABOLIC

Built the full 12×10 DP table (11 chars vs 9 chars). Key observations:
- "PARA" is a common prefix (4 chars match)
- After that, "LLELISM" must transform to "BOLIC"
- The optimal alignment yields **6** edits (substitutions + deletions)

## 2. LCS: TRANSFORMER vs RECURRENT

Built the 12×10 DP table. Common letters are {T, R, N, E}, but their positional constraints in both strings limit any valid subsequence to length **2** (e.g., "R" then "E", or "R" then "T" doesn't work since T precedes R in TRANSFORMER).

## 3. LIS of [4, 9, 2, 7, 3, 8, 1, 6, 5, 10, 3, 11]

Computed `dp[i]` (LIS length starting at index i) right-to-left:

| i | val | dp[i] | count[i] |
|---|-----|-------|----------|
| 0 | 4   | 5     | 1        |
| 2 | 2   | 5     | 4        |
| 3 | 7   | 4     | 1        |
| 4 | 3   | 4     | 3        |

Maximum length = **5**. The 5 distinct index-sequences are:
- 4,7,8,10,11 (0,3,5,9,11)
- 2,7,8,10,11 (2,3,5,9,11)
- 2,3,8,10,11 (2,4,5,9,11)
- 2,3,6,10,11 (2,4,7,9,11)
- 2,3,5,10,11 (2,4,8,9,11)

## 4. Coin Change: denominations [1, 5, 12, 19], target 47

**min_coins (DP):** Filled dp[0…47]. Best: 19+12+5+5+5+1 = 47 → **6 coins**

**greedy_coins (largest-first):** 47 → 2×19 (rem 9) → 0×12 → 1×5 (rem 4) → 4×1 → **7 coins**

**ways (multisets):** Counted non-negative solutions to a+5b+12c+19d=47:
- d=0: 26 solutions
- d=1: 11 solutions
- d=2: 2 solutions
- Total: **39**

```json
{"edit": 6, "lcs": 2, "lis": 5, "n_lis": 5, "min_coins": 6, "greedy_coins": 7, "ways": 39}
```