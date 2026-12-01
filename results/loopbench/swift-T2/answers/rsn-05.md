

# Solving All Four Parts

## Part a) Strings of length 10 over {a,b,c}, no two consecutive a's, even number of b's

I track four states: $E_0, E_1$ (ending in b/c, even/odd b's) and $A_0, A_1$ (ending in a, even/odd b's).

Recurrences:
- $E_0(n) = E_0(n\!-\!1)+E_1(n\!-\!1)+A_0(n\!-\!1)+A_1(n\!-\!1)$
- $E_1(n) = E_0(n\!-\!1)+E_1(n\!-\!1)+A_0(n\!-\!1)+A_1(n\!-\!1)$
- $A_0(n) = E_0(n\!-\!1)$, $\quad A_1(n) = E_1(n\!-\!1)$

Starting from $n=1$: $(1,1,1,0)$, iterating to $n=10$:

| n | E₀ | E₁ | A₀ | A₁ |
|---|------|------|------|------|
| 1 | 1 | 1 | 1 | 0 |
| 2 | 3 | 3 | 1 | 1 |
| 3 | 8 | 8 | 3 | 3 |
| 4 | 22 | 22 | 8 | 8 |
| 5 | 60 | 60 | 22 | 22 |
| 6 | 164 | 164 | 60 | 60 |
| 7 | 448 | 448 | 164 | 164 |
| 8 | 1224 | 1224 | 448 | 448 |
| 9 | 3344 | 3344 | 1224 | 1224 |
| 10 | 9136 | 9136 | 3344 | 3344 |

**Answer:** $E_0(10)+A_0(10) = 9136+3344 = \boxed{12480}$

## Part b) Lattice paths (0,0)→(7,5) avoiding (2,2), (4,1), (5,4)

Total paths: $\binom{12}{5}=792$.

Using inclusion–exclusion:
- $|A|$ (through (2,2)): $\binom{4}{2}\binom{7}{3}=210$
- $|B|$ (through (4,1)): $\binom{5}{1}\binom{6}{4}=75$
- $|C|$ (through (5,4)): $\binom{9}{4}\binom{3}{1}=378$
- $|A\cap B|=0$ (can't go from (2,2) down to (4,1))
- $|A\cap C|$: $\binom{4}{2}\binom{5}{2}\binom{3}{1}=180$
- $|B\cap C|$: $\binom{5}{1}\binom{4}{1}\binom{3}{1}=60$
- $|A\cap B\cap C|=0$

$|A\cup B\cup C| = 210+75+378-0-180-60+0 = 423$

**Answer:** $792-423 = \boxed{369}$

## Part c) Ordered sums of 20 using parts 1, 3, 4

Recurrence: $f(n)=f(n\!-\!1)+f(n\!-\!3)+f(n\!-\!4)$, $f(0)=1$.

Computing sequentially: $f(1)=1, f(2)=1, f(3)=2, f(4)=4, f(5)=6, f(6)=9, f(7)=15, f(8)=25, f(9)=40, f(10)=64, f(11)=104, f(12)=169, f(13)=273, f(14)=441, f(15)=714, f(16)=1156, f(17)=1870, f(18)=3025, f(19)=4895, f(20)=7921$.

**Answer:** $\boxed{7921}$

## Part d) Subsets of {1,…,15}, no two consecutive, sum ≡ 0 (mod 7)

DP with $N_i[r]$ (not including $i$) and $Y_i[r]$ (including $i$), tracking sum mod 7. After processing all 15 elements:

- $N_{15}[0] = 142$
- $Y_{15}[0] = 87$

Verification: total subsets with no two consecutive = $\sum_r(N_{15}[r]+Y_{15}[r]) = 1597 = F_{17}$ ✓

**Answer:** $142+87 = \boxed{229}$

```json
{"a": 12480, "b": 369, "c": 7921, "d": 229}
```