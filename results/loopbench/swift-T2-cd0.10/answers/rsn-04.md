

# Solving All Four Probability/Expectation Problems

## Part a) Four dice, drop lowest, remaining three sum ≥ 15

**Total outcomes:** 6⁴ = 1296

I count the complement (remaining three sum ≤ 14) by enumerating sorted quadruples (x₁ ≤ x₂ ≤ x₃ ≤ x₄) where x₂ + x₃ + x₄ ≤ 14, weighting by the number of permutations and the choices for x₁.

| x₂ | Valid (x₂,x₃,x₄) triples | Weighted count |
|----|--------------------------|----------------|
| 1  | 21 | 161 |
| 2  | 15 | 357 |
| 3  | 9  | 333 |
| 4  | 4  | 135 |

**Complement total:** 986 → **Favorable:** 1296 − 986 = 310

$$P = \frac{310}{1296} = \frac{155}{648}$$

## Part b) Three d8 dice, max − min = 4

For each valid minimum *m* ∈ {1,2,3,4}, the maximum is *m*+4. All three dice must lie in [m, m+4] (5 values) with at least one *m* and at least one *m*+4:

$$5^3 - 2\cdot4^3 + 3^3 = 125 - 128 + 27 = 24 \text{ per } m$$

**Total favorable:** 4 × 24 = 96 out of 8³ = 512

$$P = \frac{96}{512} = \frac{3}{16}$$

## Part c) 5 cards, exactly two suits

Choose 2 suits: $\binom{4}{2}=6$. From those 26 cards, all 5 must come from both suits:

$$\binom{26}{5} - 2\binom{13}{5} = 65780 - 2574 = 63206$$

**Favorable:** 6 × 63206 = 379236 out of $\binom{52}{5}=2{,}598{,}960$

$$P = \frac{379236}{2598960} = \frac{143}{980}$$

## Part d) Expected rolls until total ≥ 10

Let $E(n)$ = expected additional rolls to reach total ≥ n. Then:

$$E(n) = 1 + \tfrac{1}{6}\sum_{i=1}^{6} E(n-i), \quad E(n)=0 \text{ for } n\le 0$$

Computing recursively:

| n | E(n) |
|---|------|
| 1 | 1 |
| 2 | 7/6 |
| 3 | 49/36 |
| 4 | 343/216 |
| 5 | 2401/1296 |
| 6 | 16807/7776 |
| 7 | 117649/46656 |
| 8 | 776863/279936 |
| 9 | 5111593/1679616 |
| **10** | **33495007/10077696** |

The numerator is odd (not divisible by 2) and its digit sum is 31 (not divisible by 3), so the fraction is fully reduced.

```json
{"a": "155/648", "b": "3/16", "c": "143/980", "d": "33495007/10077696"}
```