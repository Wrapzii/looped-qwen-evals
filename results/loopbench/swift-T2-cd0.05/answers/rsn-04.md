

# Solving All Four Probability/Expectation Problems

## Part a) Four dice, drop lowest, remaining three sum ≥ 15

**Total outcomes:** 6⁴ = 1296

I count the *unfavorable* outcomes (remaining three sum ≤ 14) by enumerating sorted tuples (x₁ ≤ x₂ ≤ x₃ ≤ x₄) where x₂+x₃+x₄ ≤ 14, weighting each by the number of distinct permutations and the number of valid x₁ values.

| x₂ | # (x₃,x₄) pairs | Permutation-weighted count |
|----|-----------------|----------------------------|
| 1  | 21              | 171                        |
| 2  | 15              | 351                        |
| 3  | 9               | 333                        |
| 4  | 4               | 135                        |

**Unfavorable total = 990**, so favorable = 1296 − 990 = **306**.

$$P = \frac{306}{1296} = \frac{17}{72}$$

## Part b) Three d8 dice, max − min = 4

For a given minimum *m* (m = 1,2,3,4), all three dice must lie in {m, …, m+4} with at least one *m* and at least one m+4.

By inclusion–exclusion per *m*: 5³ − 2·4³ + 3³ = 125 − 128 + 27 = **24**

Four valid values of *m* → 4 × 24 = **96** favorable out of 8³ = 512.

$$P = \frac{96}{512} = \frac{3}{16}$$

## Part c) 5 cards, exactly two suits

Choose 2 suits: C(4,2) = 6. From those 26 cards, choose 5 with at least one from each suit:

$$\binom{26}{5} - 2\binom{13}{5} = 65{,}780 - 2{,}574 = 63{,}206$$

Favorable = 6 × 63,206 = 379,236. Total = C(52,5) = 2,598,960.

$$P = \frac{379{,}236}{2{,}598{,}960} = \frac{143}{980}$$

## Part d) Expected rolls until total ≥ 10

Let E(n) = expected additional rolls to reach total ≥ n. Then E(n) = 0 for n ≤ 0, and for n ≥ 1:

$$E(n) = 1 + \tfrac{1}{6}\sum_{i=1}^{6} E(n-i)$$

Computing sequentially:

| n | E(n) |
|---|------|
| 1 | 1 |
| 2 | 7/6 |
| 3 | 49/36 |
| 4 | 343/216 |
| 5 | 2401/1296 |
| 6 | 16807/7776 |
| 7 | 117649/46656 |
| 8 | 776887/279936 |
| 9 | 5111617/1679616 |
| **10** | **33495075/10077696** |

Reducing by GCD = 9:

$$E(10) = \frac{3{,}721{,}675}{1{,}119{,}744}$$

```json
{"a": "17/72", "b": "3/16", "c": "143/980", "d": "3721675/1119744"}
```