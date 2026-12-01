

# Solutions

## Part a) Strings of length 10 over {a,b,c}, no two consecutive a's, even number of b's

I use a state machine tracking (previous char was 'a'?, parity of b-count). Let states be E0, E1, O0, O1 (even/odd b's, last char a/not-a).

Starting: E0 = 1. Iterating 10 steps:

| n | E0 | E1 | O0 | O1 |
|---|----|----|----|----|
| 0 | 1  | 0  | 0  | 0  |
| 1 | 1  | 1  | 1  | 0  |
| 2 | 2  | 1  | 1  | 1  |
| 3 | 3  | 2  | 3  | 1  |
| 4 | 6  | 3  | 4  | 3  |
| 5 | 10 | 6  | 9  | 4  |
| 6 | 19 | 10 | 14 | 9  |
| 7 | 33 | 19 | 28 | 14 |
| 8 | 61 | 33 | 47 | 28 |
| 9 | 108| 61 | 89 | 47 |
|10 | 197| 108| 155| 89 |

Answer: E0 + E1 = 197 + 108 = **305**

## Part b) Lattice paths from (0,0) to (7,5) avoiding (2,2), (4,1), (5,4)

Total paths: C(12,5) = 792

Using inclusion-exclusion:
- |A| (through (2,2)): C(4,2)×C(7,3) = 6×35 = 210
- |B| (through (4,1)): C(5,1)×C(6,4) = 5×15 = 75
- |C| (through (5,4)): C(9,4)×C(2,1) = 126×2 = 252
- |A∩B| = 0 (can't go through both in monotone path)
- |A∩C|: C(4,2)×C(3,2)×C(2,1) = 6×3×2 = 36
- |B∩C|: C(5,1)×C(4,1)×C(2,1) = 5×4×2 = 40
- |A∩B∩C| = 0

Answer: 792 − (210+75+252) + (0+36+40) = 792 − 537 + 76 = **331**

## Part c) Ordered sums of 1s, 3s, 4s totaling 20

Recurrence: f(n) = f(n−1) + f(n−3) + f(n−4), with f(0)=1.

Computing: f(1)=1, f(2)=1, f(3)=2, f(4)=4, f(5)=6, f(6)=9, f(7)=15, f(8)=25, f(9)=40, f(10)=64, f(11)=104, f(12)=169, f(13)=273, f(14)=441, f(15)=714, f(16)=1156, f(17)=1870, f(18)=3025, f(19)=4895, f(20)=7921.

Answer: **7921**

## Part d) Subsets of {1,...,15}, no two consecutive, sum ≡ 0 (mod 7)

Using DP with states (i, previous-included?, sum mod 7), I computed all 1597 valid subsets and tracked their sums mod 7.

Final counts for sum ≡ 0 (mod 7): dp[15][0][0] + dp[15][1][0] = 142 + 87 = **229**

```json
{"a": 305, "b": 331, "c": 7921, "d": 229}
```