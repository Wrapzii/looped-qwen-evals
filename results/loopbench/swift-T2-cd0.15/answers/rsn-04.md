

# Probability & Expectation Problems

## Part a) Four dice, drop lowest, remaining three sum ≥ 15

I sorted the four dice as $x_1 \le x_2 \le x_3 \le x_4$ and counted the **complement** ($x_2+x_3+x_4 \le 14$), summing over all valid sorted quadruples with their permutation counts:

| $x_2$ | Permutations counted |
|-------|---------------------|
| 1 | 171 |
| 2 | 333 |
| 3 | 309 |
| 4 | 201 |

Complement total = **1014** out of $6^4 = 1296$.

$$P = \frac{1296 - 1014}{1296} = \frac{282}{1296} = \boxed{\frac{47}{216}}$$

## Part b) Three d8 dice, max − min = 4

For a given minimum $m \in \{1,2,3,4\}$, the maximum must be $m+4$. Using inclusion–exclusion on the range $[m,\, m+4]$:

$$5^3 - 4^3 - 4^3 + 3^3 = 125 - 64 - 64 + 27 = 24$$

Four values of $m$, disjoint events: $4 \times 24 = 96$ favorable out of $8^3 = 512$.

$$P = \frac{96}{512} = \boxed{\frac{3}{16}}$$

## Part c) 5 cards, exactly two suits

Choose 2 suits: $\binom{4}{2}=6$. For each pair, all 5 cards from those 26 cards minus all 5 from a single suit:

$$\binom{26}{5} - 2\binom{13}{5} = 65780 - 2574 = 63206$$

Total favorable: $6 \times 63206 = 379236$ out of $\binom{52}{5}=2598960$.

$$P = \frac{379236}{2598960} = \boxed{\frac{143}{980}}$$

## Part d) Expected rolls until total ≥ 10

Let $E(n)$ = expected additional rolls to reach total $\ge n$. For $n \le 6$:

$$E(n) = \left(\frac{7}{6}\right)^{n-1}$$

For $n > 6$, the recurrence $E(n) = 1 + \frac{1}{6}\sum_{k=1}^{6} E(n-k)$ breaks the simple pattern. Computing sequentially:

| $n$ | $E(n)$ |
|-----|--------|
| 7 | 117649/46656 |
| 8 | 776887/279936 |
| 9 | 5111617/1679616 |
| **10** | **33495175/10077696** |

The numerator is odd and not divisible by 3, so the fraction is fully reduced.

$$E = \boxed{\frac{33495175}{10077696}}$$

```json
{"a": "47/216", "b": "3/16", "c": "143/980", "d": "33495175/10077696"}
```