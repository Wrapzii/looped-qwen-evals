

# Solving All Four Parts

## Part a) Strings of length 10 over {a,b,c}: no consecutive a's, even number of b's

I use a 4-state DP tracking (ends in a / ends in b-or-c) × (even b's / odd b's):

| n | E₀ | E₁ | A₀ | A₁ |
|---|------|------|------|------|
| 0 | 1 | 0 | 0 | 0 |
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

Answer = E₀(10) + A₀(10) = 9136 + 3344 = **12480**

## Part b) Lattice paths (0,0)→(7,5) avoiding (2,2), (4,1), (5,4)

Total paths: C(12,5) = 792

Using inclusion-exclusion:
- |A| through (2,2): C(4,2)·C(8,3) = 6·56 = 336
- |B| through (4,1): C(5,1)·C(7,4) = 5·35 = 175
- |C| through (5,4): C(9,4)·C(3,1) = 126·3 = 378
- |A∩B| = 0 (incompatible: (4,1) is below-left of (2,2))
- |A∩C|: C(4,2)·C(5,2)·C(3,1) = 6·10·3 = 180
- |B∩C|: C(5,1)·C(4,3)·C(3,1) = 5·4·3 = 60
- |A∩B∩C| = 0

Result: 792 − 336 − 175 − 378 + 180 + 60 = **143**

## Part c) Ordered sums of 1, 3, 4 equaling 20

Recurrence: $a_n = a_{n-1} + a_{n-3} + a_{n-4}$, with $a_0 = 1$.

Computing sequentially: a₁=1, a₂=1, a₃=2, a₄=4, a₅=6, a₆=9, a₇=15, a₈=25, a₉=40, a₁₀=64, a₁₁=104, a₁₂=169, a₁₃=273, a₁₄=441, a₁₅=714, a₁₆=1156, a₁₇=1870, a₁₈=3025, a₁₉=4895, a₂₀=**7921**

## Part d) Subsets of {1,…,15}, no consecutive, sum ≡ 0 (mod 7)

DP over elements 1–15, tracking (previous element included?) × (sum mod 7). After verifying the total count matches F(17)=1597:

- M₁₅[j=0]: [141, 140, 141, 141, 140, 143, 141]
- M₁₅[j=1]: [87, 87, 87, 87, 87, 87, 88]

Answer = 141 + 87 = **228**

```json
{"a": 12480, "b": 143, "c": 7921, "d": 228}
```