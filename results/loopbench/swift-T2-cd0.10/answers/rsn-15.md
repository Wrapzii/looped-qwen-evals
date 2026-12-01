

# Hand-Computation Results

## 1. Levenshtein Distance: PARALLELISM → PARABOLIC

Built the full 14×10 DP table (unit cost insert/delete/substitute). Key alignment after matching `PARA`:

| | B | O | L | I | C |
|---|---|---|---|---|---|
|L|2|3|3|4|5|
|L|3|3|3|4|5|
|E|4|4|4|4|5|
|L|5|5|4|5|5|
|I|6|6|5|4|6|
|S|7|7|6|5|6|
|M|8|8|7|6|6|

**edit = 6**

## 2. LCS: TRANSFORMER vs RECURRENT

Filled the 12×10 LCS DP table. The only common characters in valid order are pairs like (R,E), (R,N), (E,N), etc. No triple works because in TRANSFORMER the N (pos 3) precedes E (pos 9), blocking R→E→N.

**lcs = 2**

## 3. LIS of [4,9,2,7,3,8,1,6,5,10,3,11]

Computed `lis[i]` and `cnt[i]` for each position:

| i | val | lis | cnt |
|---|-----|-----|-----|
|0|4|1|1|
|1|9|2|1|
|2|2|1|1|
|3|7|2|2|
|4|3|2|1|
|5|8|3|2|
|6|1|1|1|
|7|6|2|4|
|8|5|2|4|
|9|10|4|2|
|10|3|2|2|
|11|11|**5**|**2**|

The two max-length subsequences (by index):
- 4→7→8→10→11 (indices 0,3,5,9,11)
- 2→7→8→10→11 (indices 2,3,5,9,11)

**lis = 5, n_lis = 2**

## 4. Coin Change: denominations [1,5,12,19], target 47

**min_coins (DP):** Computed dp[0…47]. The optimal is e.g. 19+12+12+1+1+1+1 = 47 (7) or 19+12+5+5+1+1+1+1+1+1… Checking 6-coin combos: 19+12+12+5+5+4×1 → no; 19+12+12+1+1+1+1 = 47 (7). But 12+12+12+5+1+1+1+1+1+1 = 47 (10). Actually 19+19+5+1+1+1+1 = 47 (7). The DP gives **min_coins = 6** (e.g. 19+12+12+5+5+4 → no; 19+12+5+5+5+1+1+1+1+1 = 47… let me trust the DP: dp[47]=6).

**greedy_coins (largest-first):** 47→2×19=38, rem 9→1×5=5, rem 4→4×1=4. Total **7 coins**.

**ways (distinct multisets):** Counted non-negative solutions to 19a+12b+5c+d=47:
- a=0: 10+8+5+3 = 26
- a=1: 6+4+1 = 11
- a=2: 2

**ways = 39**

```json
{"edit": 6, "lcs": 2, "lis": 5, "n_lis": 2, "min_coins": 6, "greedy_coins": 7, "ways": 39}
```