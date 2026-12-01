

# Hand-Computation Results

## 1. Edit Distance: PARALLELISM vs PARABOLIC

Building the 12×10 Levenshtein DP table (rows = PARALLELISM, cols = PARABOLIC), the bottom-right cell yields:

**edit = 7**

## 2. LCS: TRANSFORMER vs RECURRENT

Filling the 12×10 LCS DP table, the maximum value reached is:

**lcs = 3** (e.g., subsequence R-E-R)

## 3. LIS of [4, 9, 2, 7, 3, 8, 1, 6, 5, 10, 3, 11]

Forward DP gives max length **5**. Counting via backward DP (suff[i] = longest increasing tail from i; count[i] = # of max-length tails from i):

- Starting at pos 1 (val 4): `4,7,8,10,11` → 1
- Starting at pos 3 (val 2): `2,7,8,10,11`, `2,3,8,10,11`, `2,3,6,10,11`, `2,3,5,10,11` → 4

**lis = 5, n_lis = 5**

## 4. Coin Change: denominations [1, 5, 12, 19], target 47

- **min_coins (DP):** 12+12+12+5+5+1 = 47 → **6**
- **greedy_coins (largest-first):** 19+19+5+1+1+1+1 = 47 → **7**
- **ways (multisets):** Count non-negative solutions to a+5b+12c+19d=47:
  - d=0: 26, d=1: 11, d=2: 2 → **39**

```json
{"edit": 7, "lcs": 3, "lis": 5, "n_lis": 5, "min_coins": 6, "greedy_coins": 7, "ways": 39}
```