

# Solving All Four Parts

## Part a) Strings of length 10 over {a,b,c}, no consecutive a's, even number of b's

I use a 4-state DP tracking (ends in a / ends in b or c) × (even b's / odd b's):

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

Answer: E₀(10) + A₀(10) = 9136 + 3344 = **12480**

## Part b) Lattice paths (0,0)→(7,5) avoiding (2,2), (4,1), (5,4)

Total paths: C(12,5) = 792

Using inclusion-exclusion:
- |A| through (2,2): C(4,2)·C(7,3) = 210
- |B| through (4,1): C(5,1)·C(6,4) = 75
- |C| through (5,4): C(9,4)·C(3,1) = 378
- |A∩B| = 0 (can't go from (2,2) to (4,1) with only right/up steps)
- |A∩C| = 6·10·3 = 180
- |B∩C| = 5·4·3 = 60
- |A∩B∩C| = 0

Result: 792 − 210 − 75 − 378 + 180 + 60 = **369**

## Part c) Ordered sums of 1, 3, 4 equaling 20

Recurrence: f(n) = f(n−1) + f(n−3) + f(n−4), f(0)=1

Computing through: f(5)=6, f(8)=25, f(10)=64, f(12)=169, f(15)=714, f(16)=1156, f(17)=1870, f(18)=3025, f(19)=4895

f(20) = 4895 + 1870 + 1156 = **7921**

## Part d) Subsets of {1,…,15}, no consecutive integers, sum ≡ 0 (mod 7)

DP over (element index, previous chosen?, sum mod 7). Tracking all 7 residues through 15 elements:

| i | dp[i][0] (not chosen) | dp[i][1] (chosen) |
|---|---|---|
| 14 | [87,86,86,86,87,87,86] | [53,53,54,52,54,54,54] |
| 15 | [140,139,140,138,141,141,140] | [86,87,86,86,86,87,87] |

Answer: dp[15][0][0] + dp[15][1][0] = 140 + 86 = **226**

```json
{"a": 12480, "b": 369, "c": 7921, "d": 226}
```