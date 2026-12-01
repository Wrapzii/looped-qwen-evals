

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

**Even b's total = E₀(10) + A₀(10) = 9136 + 3344 = 12480**

## Part b) Lattice paths (0,0)→(7,5) avoiding (2,2), (4,1), (5,4)

Total paths: $\binom{12}{5} = 792$

Using inclusion-exclusion:
- Through (2,2): $\binom{4}{2}\binom{8}{3} = 6×56 = 336$
- Through (4,1): $\binom{5}{1}\binom{7}{3} = 5×35 = 175$
- Through (5,4): $\binom{9}{4}\binom{3}{1} = 126×3 = 378$
- Through (2,2)∩(5,4): $6×10×3 = 180$
- Through (4,1)∩(5,4): $5×4×3 = 60$
- (2,2)∩(4,1) = 0 (mutually unreachable in order)

Result: $792 - (336+175+378) + (180+60) = 792 - 889 + 240 = \mathbf{143}$

## Part c) Ordered sums of 1, 3, 4 totaling 20

Recurrence: $f(n) = f(n-1) + f(n-3) + f(n-4)$, $f(0)=1$

Computing through f(20): 1, 1, 1, 2, 4, 6, 9, 15, 25, 40, 64, 104, 169, 273, 441, 714, 1156, 1870, 3025, 4895, **7921**

## Part d) Subsets of {1,…,15}, no consecutive, sum ≡ 0 (mod 7)

DP over elements 1–15, tracking (element included? × sum mod 7). After full computation:

- a₁₅ (15 not included) = [142, 141, 141, 140, 141, 140, 142]
- b₁₅ (15 included) = [87, 88, 87, 87, 87, 87, 87]

Total valid subsets = 1597 = F₁₇ ✓

**Sum ≡ 0 (mod 7): a₁₅[0] + b₁₅[0] = 142 + 87 = 229**

```json
{"a": 12480, "b": 143, "c": 7921, "d": 229}
```