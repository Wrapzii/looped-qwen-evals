

# Solutions

## Part a) Strings of length 10 over {a,b,c}, no consecutive a's, even number of b's

I use a 6-state transfer matrix tracking (last character ∈ {a, b, c}, parity of b-count).

| Length | S(a,even) | S(a,odd) | S(b,even) | S(b,odd) | S(c,even) | S(c,odd) |
|--------|-----------|----------|-----------|----------|-----------|----------|
| 1 | 1 | 0 | 1 | 0 | 1 | 0 |
| 2 | 2 | 0 | 2 | 1 | 2 | 1 |
| 3 | 4 | 2 | 5 | 3 | 5 | 3 |
| 4 | 10 | 6 | 12 | 10 | 12 | 10 |
| 5 | 24 | 20 | 32 | 28 | 32 | 28 |
| 6 | 64 | 56 | 84 | 80 | 84 | 80 |
| 7 | 168 | 160 | 228 | 220 | 228 | 220 |
| 8 | 456 | 440 | 616 | 608 | 616 | 608 |
| 9 | 1232 | 1216 | 1680 | 1664 | 1680 | 1664 |
| 10 | 3360 | 3328 | 4576 | 4560 | 4576 | 4560 |

Even b-count = S(a,even) + S(b,even) + S(c,even) = 3360 + 4576 + 4576 = **12512**

## Part b) Lattice paths (0,0)→(7,5) avoiding (2,2), (4,1), (5,4)

Total paths: C(12,5) = 792.

By inclusion-exclusion:
- |A| (through (2,2)): C(4,2)·C(8,3) = 6·56 = 336
- |B| (through (4,1)): C(5,1)·C(7,4) = 5·35 = 175
- |C| (through (5,4)): C(9,4)·C(3,1) = 126·3 = 378
- |A∩B| = 0 (can't go monotonically from (2,2) to (4,1))
- |A∩C|: C(4,2)·C(5,2)·C(3,1) = 6·10·3 = 180
- |B∩C|: C(5,1)·C(4,3)·C(3,1) = 5·4·3 = 60
- |A∩B∩C| = 0

Answer = 792 − 336 − 175 − 378 + 180 + 60 = **143**

## Part c) Ordered sums of 1, 3, 4 equaling 20

Recurrence: f(n) = f(n−1) + f(n−3) + f(n−4), f(0)=1.

Computing sequentially: f(5)=6, f(10)=64, f(15)=714, f(20) = f(19)+f(17)+f(16) = 4895+1870+1156 = **7921**

## Part d) Subsets of {1,…,15}, no two consecutive, sum ≡ 0 (mod 7)

Using DP with states (i not chosen, sum mod 7) and (i chosen, sum mod 7):

- dp[i][s] = dp[i−1][s] + dp2[i−1][s]
- dp2[i][s] = dp[i−1][(s−i) mod 7]

After computing through i = 15:
- dp[15] = [142, 141, 141, 140, 141, 141, 141]
- dp2[15] = [87, 88, 87, 87, 87, 87, 87]

Answer = dp[15][0] + dp2[15][0] = 142 + 87 = **229**

```json
{"a": 12512, "b": 143, "c": 7921, "d": 229}
```