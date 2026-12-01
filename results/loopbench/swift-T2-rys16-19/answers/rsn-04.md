

# Solutions

## Part a) Four dice, drop lowest, P(remaining three sum ≥ 15)

Total outcomes: 6⁴ = 1296. I count the complement (top three sum ≤ 14) by the value of the minimum die *m*:

| m | All ≥ m, sum ≤ 14+m | All ≥ m+1, sum ≤ 14+m | Count (min = m) |
|---|---|---|---|
| 1 | 861 | 270 | 591 |
| 2 | 355 | 150 | 205 |
| 3 | 190 | 66 | 124 |
| 4 | 80 | 16 | 64 |
| 5 | 16 | 1 | 15 |

Complement total = 591+205+124+64+15 = **1099**

P = (1296 − 1099)/1296 = **197/1296**

## Part b) Three 8-sided dice, P(max − min = 4)

For each valid minimum *m* ∈ {1,2,3,4}, all three dice lie in [m, m+4] (6 values) with at least one at each endpoint:

6³ − 2·5³ + 4³ = 216 − 250 + 64 = **30** per value of *m*

Total favorable = 4 × 30 = 120. P = 120/512 = **15/64**

## Part c) 5 cards, exactly two suits

- Choose 2 suits: C(4,2) = 6
- Choose 5 from those 24 cards, minus all-from-one-suit: C(24,5) − 2·C(12,5) = 42504 − 1584 = 40920
- Total favorable: 6 × 40920 = 245520
- Total hands: C(52,5) = 2598960

P = 245520/2598960 = **1023/10829**

## Part d) Expected rolls until total ≥ 10

Let E(n) = expected additional rolls from current total *n*. For n < 10:

$$E(n) = 1 + \tfrac{1}{6}\sum_{k=1}^{6} E(n+k), \quad E(n)=0 \text{ for } n\ge 10$$

Computing recursively:

| n | E(n) |
|---|---|
| 9 | 1 |
| 8 | 7/6 |
| 7 | 49/36 |
| 6 | 343/216 |
| 5 | 2401/1296 |
| 4 | 16813/7776 |
| 3 | 107749/46656 |
| 2 | 766999/279936 |
| 1 | 5042185/1679616 |
| 0 | **33011311/10077696** |

Since 10077696 = 6⁹ = 2⁹·3⁹ and 33011311 is divisible by neither 2 nor 3, the fraction is fully reduced.

```json
{"a": "197/1296", "b": "15/64", "c": "1023/10829", "d": "33011311/10077696"}
```