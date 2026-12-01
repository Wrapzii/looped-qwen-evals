

# Solving All Four Probability/Expectation Problems

## Part a) Four dice, drop lowest, remaining three sum ≥ 15

I enumerate sorted 4-tuples $(a,b,c,d)$ with $a \le b \le c \le d$ and $b+c+d \ge 15$, then count permutations:

| (b,c,d) | a values | Permutations |
|---------|----------|-------------|
| (3,6,6) | 1,2,3 | 12+12+6 = 30 |
| (4,5,6) | 1,2,3,4 | 24+24+24+12 = 84 |
| (4,6,6) | 1,2,3,4 | 12+12+12+6 = 42 |
| (5,5,5) | 1–5 | 4+4+4+4+1 = 17 |
| (5,5,6) | 1–5 | 12+12+12+12+4 = 52 |
| (5,6,6) | 1–5 | 12+12+12+12+6 = 54 |
| (6,6,6) | 1–6 | 4+4+4+4+4+1 = 21 |

**Total favorable = 300**, out of $6^4 = 1296$.

$$\frac{300}{1296} = \frac{25}{108}$$

## Part b) Three d8 dice, max − min = 4

For minimum $m \in \{1,2,3,4\}$, maximum is $m+4$. All three dice must lie in $[m,\,m+4]$ with at least one at each endpoint:

$$5^3 - 2\cdot 4^3 + 3^3 = 125 - 128 + 27 = 24 \text{ per } m$$

Total favorable = $4 \times 24 = 96$, out of $8^3 = 512$.

$$\frac{96}{512} = \frac{3}{16}$$

## Part c) 5 cards, exactly two suits

Choose 2 suits: $\binom{4}{2}=6$. From those 26 cards, choose 5 with at least one from each suit:

$$\binom{26}{5} - 2\binom{13}{5} = 65780 - 2574 = 63206$$

Total favorable = $6 \times 63206 = 379236$, out of $\binom{52}{5} = 2598960$.

$$\frac{379236}{2598960} = \frac{143}{980}$$

## Part d) Expected rolls until total ≥ 10

Let $E(n)$ = expected additional rolls to reach total $\ge n$. For $n \le 6$: $E(n) = (7/6)^{n-1}$. For $n > 6$:

$$E(n) = 1 + \frac{1}{6}\sum_{i=1}^{6} E(n-i)$$

Computing sequentially:

| n | E(n) |
|---|------|
| 7 | 117643/46656 |
| 8 | 776761/279936 |
| 9 | 5110515/1679616 |
| **10** | **33470021/10077696** |

Since $10077696 = 6^9 = 2^9 \cdot 3^9$ and 33470021 is odd with digit-sum 20 (not divisible by 3), the fraction is fully reduced.

```json
{"a": "25/108", "b": "3/16", "c": "143/980", "d": "33470021/10077696"}
```