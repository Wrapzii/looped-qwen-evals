

# Solving All Four Probability/Expectation Problems

## Part a) Four dice, drop lowest, remaining three sum ≥ 15

I need to count 4-tuples $(d_1,d_2,d_3,d_4)$ where $S - \min \geq 15$ out of $6^4 = 1296$ total.

**Complement** ($S - \min \leq 14$), broken by minimum value $m$:

| $m$ | Constraint | Count |
|-----|-----------|-------|
| 1 | $S \leq 15$, $\geq$ one 1 | 591 |
| 2 | $S \leq 16$, all $\geq$ 2, $\geq$ one 2 | 289 |
| 3 | $S \leq 17$, all $\geq$ 3, $\geq$ one 3 | 91 |
| 4 | $S \leq 18$, all $\geq$ 4, $\geq$ one 4 | 14 |
| 5 | $S \leq 19$, all $\geq$ 5 | 0 (min sum = 20) |
| 6 | $S \leq 20$, all = 6 | 0 (S = 24) |

**Complement total** = 985, so favorable = $1296 - 985 = 311$.

$$P = \frac{311}{1296}$$

## Part b) Three d8, max − min = 4

For minimum $m \in \{1,2,3,4\}$, we need all values in $[m, m+4]$ (5 values) with at least one $m$ and at least one $m+4$:

$$5^3 - 2\cdot 4^3 + 3^3 = 125 - 128 + 27 = 24 \text{ per } m$$

Total favorable = $4 \times 24 = 96$ out of $8^3 = 512$.

$$P = \frac{96}{512} = \frac{3}{16}$$

## Part c) 5 cards, exactly two suits

Choose 2 suits: $\binom{4}{2} = 6$. From 26 cards, choose 5 with at least one from each suit:

$$\binom{26}{5} - 2\binom{13}{5} = 65780 - 2574 = 63206$$

Total favorable = $6 \times 63206 = 379236$ out of $\binom{52}{5} = 25425$.

$$P = \frac{379236}{25425} = \frac{126412}{8475}$$

## Part d) Expected rolls until total ≥ 10

Using $E(n) = 1 + \frac{1}{6}\sum_{i=1}^{6} E(n-i)$ with $E(n)=0$ for $n\leq 0$:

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
| 9 | $5112423/1679616$ |
| **10** | **$33482589/10077696$** |

Reducing by GCD = 3:

$$E = \frac{11160863}{3359232}$$

```json
{"a": "311/1296", "b": "3/16", "c": "126412/8475", "d": "11160863/3359232"}
```