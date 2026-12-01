

# Hand-Computation Results

## 1. Levenshtein Distance: PARALLELISM → PARABOLIC

Built the full 12×10 DP table. The first 4 characters (P-A-R-A) match perfectly. After that, the optimal alignment is:

| s1 (PARALLELISM) | P | A | R | A | L | L | E | L | I | S | M |
|---|---|---|---|---|---|---|---|---|---|---|---|
| s2 (PARABOLIC)   | P | A | R | A | B | O | O | L | I | C |  |

4 substitutions (L→B, L→O, E→O, S→C) + 1 deletion (M) = **5**

## 2. LCS: TRANSFORMER & RECURRENT

Built the 12×10 DP table. Key matches found: R, E, T (or R, R, E, etc.). The maximum chain reaches **3** (e.g., "R-E-T" or "R-R-E").

## 3. LIS of [4,9,2,7,3,8,1,6,5,10,3,11]

Computed `dp[i]` (LIS ending at i) and `cnt[i]`:

| i | val | dp | cnt |
|---|-----|----|-----|
| 0 | 4   | 1  | 1   |
| 1 | 9   | 2  | 1   |
| 2 | 2   | 1  | 1   |
| 3 | 7   | 2  | 2   |
| 4 | 3   | 2  | 1   |
| 5 | 8   | 3  | 3   |
| 6 | 1   | 1  | 1   |
| 7 | 6   | 3  | 1   |
| 8 | 5   | 3  | 1   |
| 9 | 10  | 4  | 5   |
|10 | 3   | 2  | 2   |
|11 | 11  | 5  | 5   |

Max length = **5**, count = **5** (e.g., 2-7-8-10-11, 2-3-8-10-11, 4-7-8-10-11, 2-3-6-10-11, 2-3-5-10-11)

## 4. Coin Change: target 47, denominations [1, 5, 12, 19]

**min_coins (DP):** `dp[47] = 6` (achieved by 12+12+12+5+5+1)

**greedy_coins (largest-first):** 47→19(×2)→9→5(×1)→4→1(×4) = **7** coins

**ways (multisets):** Counted non-negative solutions to a+5b+12c+19d=47:
- d=0: c=0(10) + c=1(8) + c=2(5) + c=3(3) = 26
- d=1: c=0(6) + c=1(4) + c=2(1) = 11
- d=2: c=0(2) = 2

Total = **39**

```json
{"edit": 5, "lcs": 3, "lis": 5, "n_lis": 5, "min_coins": 6, "greedy_coins": 7, "ways": 39}
```