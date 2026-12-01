

# Solutions

## Part a) Four dice, drop lowest, P(sum of top 3 ≥ 15)

Sorting the four dice as $a \leq b \leq c \leq d$, we need $b+c+d \geq 15$.

Enumerating valid $(b,c,d)$ triples and counting valid $a$ values (where $1 \leq a \leq b$):

| (b,c,d) | Sum | # valid a |
|---------|-----|-----------|
| (3,6,6) | 15 | 3 |
| (4,5,6) | 15 | 4 |
| (5,5,5) | 15 | 5 |
| (4,6,6) | 16 | 4 |
| (5,5,6) | 16 | 5 |
| (5,6,6) | 17 | 5 |
| (6,6,6) | 18 | 6 |

Total favorable = 3+4+5+4+5+5+6 = **32** out of 6⁴ = 1296.

$$P = \frac{32}{1296} = \frac{2}{81}$$

## Part b) Three 8-sided dice, P(max − min = 4)

For minimum $m \in \{1,2,3,4\}$, maximum is $m+4$. All three dice must fall in $\{m, \ldots, m+4\}$ (5 values) with at least one showing $m$ and at least one showing $m+4$.

By inclusion-exclusion per $m$: $5^3 - 2\cdot4^3 + 3^3 = 125 - 128 + 27 = 24$.

Total favorable = $4 \times 24 = 96$ out of $8^3 = 512$.

$$P = \frac{96}{512} = \frac{3}{16}$$

## Part c) 5 cards, exactly two suits

Choose 2 suits: $\binom{4}{2} = 6$. From 26 cards of those suits, subtract all-one-suit hands:

$$6\left[\binom{26}{5} - 2\binom{13}{5}\right] = 6[65780 - 2574] = 379236$$

$$P = \frac{379236}{2598960} = \frac{143}{980}$$

## Part d) Expected rolls until total ≥ 10

Using $E(n) = 1 + \frac{1}{6}\sum_{i=1}^{6} E(n+i)$ with $E(n)=0$ for $n\geq 10$:

| n | E(n) |
|---|------|
| 9 | 1 |
| 8 | 7/6 |
| 7 | 49/36 |
| 6 | 343/216 |
| 5 | 2401/1296 |
| 4 | 16807/7776 |
| 3 | 117749/46656 |
| 2 | 776963/279936 |
| 1 | 5115545/1679616 |
| 0 | 33404907/10077696 |

Dividing numerator and denominator by 3:

$$E(0) = \frac{11134969}{3359232}$$

```json
{"a": "2/81", "b": "3/16", "c": "143/980", "d": "11134969/3359232"}
```