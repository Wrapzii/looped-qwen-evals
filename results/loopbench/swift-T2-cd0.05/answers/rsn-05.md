

# Solving All Four Parts

## Part a) Strings of length 10 over {a,b,c}: no consecutive a's, even number of b's

I use a 4-state DP tracking (ends in a / ends in non-a) × (even b's / odd b's):

| n | E₀ | E₁ | A₀ | A₁ |
|---|-----|-----|-----|-----|
| 0 | 1 | 0 | 0 | 0 |
| 1 | 1 | 1 | 1 | 0 |
| 2 | 3 | 3 | 1 | 1 |
| 3 | 7 | 8 | 3 | 3 |
| 4 | 18 | 21 | 7 | 8 |
| 5 | 46 | 54 | 18 | 21 |
| 6 | 118 | 139 | 46 | 54 |
| 7 | 303 | 357 | 118 | 139 |
| 8 | 778 | 917 | 303 | 357 |
| 9 | 1998 | 2355 | 778 | 917 |
| 10 | 5131 | 6048 | 1998 | 2355 |

Answer = E₀(10) + A₀(10) = 5131 + 1998 = **7129**

## Part b) Lattice paths (0,0)→(7,5) avoiding (2,2), (4,1), (5,4)

Total paths: $\binom{12}{5} = 792$

Using inclusion-exclusion:
- Through (2,2): $\binom{4}{2}\binom{8}{5} = 336$
- Through (4,1): $\binom{5}{4}\binom{7}{3} = 175$
- Through (5,4): $\binom{9}{5}\binom{3}{2} = 378$
- Through (2,2)∩(5,4): $6·10·3 = 180$
- Through (4,1)∩(5,4): $5·4·3 = 60$
- (2,2)∩(4,1) = 0 (incompatible directions)
- Triple intersection = 0

Result: $792 - 336 - 175 - 378 + 180 + 60 = \textbf{143}$

## Part c) Ordered sums of 1, 3, 4 equaling 20

Recurrence: $f(n) = f(n-1) + f(n-3) + f(n-4)$, $f(0)=1$

Computing up: 1, 1, 1, 2, 4, 6, 9, 15, 25, 40, 64, 104, 169, 273, 441, 714, 1156, 1870, 3025, 4895, **7921**

## Part d) Subsets of {1,...,15}, no consecutive, sum ≡ 0 (mod 7)

DP with state (index, previous included?, sum mod 7). Tracking all 7 residues through 15 elements:

At i=15: dp[15][0] = [52,52,52,53,52,52,51], dp[15][1] = [32,32,32,32,33,32,32]

Answer = dp[15][0][0] + dp[15][1][0] = 52 + 32 = **84**

```json
{"a": 7129, "b": 143, "c": 7921, "d": 84}
```