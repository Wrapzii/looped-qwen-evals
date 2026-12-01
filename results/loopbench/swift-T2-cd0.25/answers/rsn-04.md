

# Probability & Expectation Problems

## Part a) Four dice, drop lowest, remaining three sum ≥ 15

I sorted the four dice as $x_1 \le x_2 \le x_3 \le x_4$ and counted the complement (top three sum ≤ 14) by enumerating all valid $(x_2, x_3, x_4)$ triples and weighting by the number of permutations for each $x_1$ choice.

| $x_2$ | Permutation count |
|-------|-----------------|
| 1 | 171 |
| 2 | 333 |
| 3 | 309 |
| 4 | 117 |

**Complement total = 930** out of $6^4 = 1296$.

$$P = \frac{1296 - 930}{1296} = \frac{366}{1296} = \frac{61}{216}$$

## Part b) Three d8 dice, max − min = 4

For a given minimum $m \in \{1,2,3,4\}$, the maximum is $m+4$. All three values lie in $\{m,\dots,m+4\}$ (5 values) with at least one $m$ and at least one $m+4$:

$$5^3 - 2\cdot 4^3 + 3^3 = 125 - 128 + 27 = 24$$

Four valid values of $m$ give $4 \times 24 = 96$ favorable outcomes out of $8^3 = 512$.

$$P = \frac{96}{512} = \frac{3}{16}$$

## Part c) 5 cards, exactly two suits

Choose 2 suits: $\binom{4}{2}=6$. From 26 cards of those suits, subtract the all-one-suit cases:

$$6\left[\binom{26}{5} - 2\binom{13}{5}\right] = 6[65780 - 2574] = 379236$$

$$P = \frac{379236}{2598960} = \frac{143}{980}$$

## Part d) Expected rolls until total ≥ 10

Let $E(n)$ = expected additional rolls to reach total $\ge n$. Then:

$$E(n) = 1 + \frac{1}{6}\sum_{i=1}^{\min(6,n)} E(n-i), \quad E(k)=0 \text{ for } k\le 0$$

Computing recursively:

| $n$ | $E(n)$ |
|-----|--------|
| 1 | $1$ |
| 2 | $7/6$ |
| 3 | $49/36$ |
| 4 | $343/216$ |
| 5 | $2401/1296$ |
| 6 | $16807/7776$ |
| 7 | $117749/46656$ |
| 8 | $776867/279936$ |
| 9 | $5111741/1679616$ |
| **10** | **$33483635/10077696$** |

Since $10077696 = 6^9 = 2^9\cdot 3^9$ and $33483635$ is divisible by neither 2 nor 3, the fraction is fully reduced.

```json
{"a": "61/216", "b": "3/16", "c": "143/980", "d": "33483635/10077696"}
```