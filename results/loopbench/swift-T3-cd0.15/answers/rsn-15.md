

# Hand-Computation

## 1. Edit Distance: PARALLELISM → PARABOLIC

Building the full 12×10 Levenshtein DP table (rows = PARALLELISM, cols = PARABOLIC):

|   | 0 | P | A | R | A | B | O | L | I | C |
|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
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

Filling the 12×10 LCS table (match → diagonal+1, else max of up/left):

The final cell gives **lcs = 3** (e.g., subsequence R-R-E at positions 1,7,9 in TRANSFORMER and 0,4,6 in RECURRENT).

## 3. LIS of [4,9,2,7,3,8,1,6,5,10,3,11]

Computing `dp[i]` (LIS length ending at i) and `count[i]` (number of such LIS):

| i | val | dp | count |
|---|-----|----|-------|
| 0 | 4   | 1  | 1     |
| 1 | 9   | 2  | 1     |
| 2 | 2   | 1  | 1     |
| 3 | 7   | 2  | 2     |
| 4 | 3   | 2  | 1     |
| 5 | 8   | 3  | 3     |
| 6 | 1   | 1  | 1     |
| 7 | 6   | 3  | 1     |
| 8 | 5   | 3  | 1     |
| 9 | 10  | 4  | 5     |
|10 | 3   | 2  | 2     |
|11 | 11  | 5  | 5     |

The 5 LIS (by index) are:
- 4,7,8,10,11 (0,3,5,9,11)
- 2,7,8,10,11 (2,3,5,9,11)
- 2,3,8,10,11 (2,4,5,9,11)
- 2,3,6,10,11 (2,4,7,9,11)
- 2,3,5,10,11 (2,4,8,9,11)

**lis = 5, n_lis = 5**

## 4. Coin Change: denominations [1,5,12,19], target 47

**min_coins (DP):** Tracing the recurrence, the optimal is e.g. 19+19+5+1+1+1 = 47 → **6 coins**. (Verified 5 coins impossible via 18a+11b+4c=42 with a+b+c≤5.)

**greedy_coins (largest-first):** 47→19(28)→19(9)→5(4)→1(3)→1(2)→1(1)→1(0) → **7 coins**.

**ways (distinct multisets):** Count non-negative solutions to a+5b+12c+19d=47:
- d=0: 10+8+5+3 = 26
- d=1: 6+4+1 = 11
- d=2: 2
- d≥3: 0

Total = **39**

```json
{"edit": 5, "lcs": 3, "lis": 5, "n_lis": 5, "min_coins": 6, "greedy_coins": 7, "ways": 39}
```