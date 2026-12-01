

# Probability & Expectation Problems

## Part a) Four d6, drop lowest, remaining three sum ≥ 15

I count the complement (sum of top three ≤ 14) by the value of the minimum die *m*:

| m | 4-tuples with all ≥ m, S ≤ 14+m | Subtract all ≥ m+1 | Count |
|---|---|---|---|
| 1 | 861 | 310 | 551 |
| 2 | 433 | 66 | 367 |
| 3 | 122 | 5 | 117 |
| 4 | 15 | 0 | 15 |

Complement total = 1050. Favorable = 1296 − 1050 = 246.

**P = 246/1296 = 41/216**

## Part b) Three d8, max − min = 4

For each minimum *m* ∈ {1,2,3,4}, the max is *m*+4. All three dice must lie in [*m*, *m*+4] with at least one at each end:

$$5^3 - 2\cdot4^3 + 3^3 = 125 - 128 + 27 = 24$$

Total favorable = 4 × 24 = 96. Total outcomes = 512.

**P = 96/512 = 3/16**

## Part c) 5 cards, exactly two suits

Choose 2 suits: C(4,2) = 6. From 26 cards of those suits, choose 5, subtract monochromatic hands:

$$6\bigl[\binom{26}{5} - 2\binom{13}{5}\bigr] = 6(65780 - 2574) = 379236$$

$$P = \frac{379236}{2598960} = \frac{143}{980}$$

## Part d) Expected rolls until total ≥ 10

Let E(n) = expected additional rolls to reach total ≥ n. For n ≤ 7 the recurrence yields the clean pattern E(n) = (7/6)^(n−1). For n ≥ 8 the upper-bound of 6 on each die breaks the pattern:

| n | E(n) |
|---|---|
| 1–7 | (7/6)^(n−1) |
| 8 | 776887/279936 |
| 9 | 5111617/1679616 |
| **10** | **33495151/10077696** |

33495151 is odd and its digit-sum is 31 (not divisible by 3), so the fraction is fully reduced.

```json
{"a": "41/216", "b": "3/16", "c": "143/980", "d": "33495151/10077696"}
```