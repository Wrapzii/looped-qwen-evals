

# Solutions

## Part a) Strings of length 10 over {a,b,c}: no two consecutive a's, even number of b's

I set up a 4-state DP tracking (ends in a / ends in b-or-c) × (even b's / odd b's):

| n | E₀ | E₁ | A₀ | A₁ | Total |
|---|-----|-----|-----|-----|-------|
| 0 | 1 | 0 | 0 | 0 | 1 |
| 1 | 1 | 1 | 1 | 0 | 3 |
| 2 | 3 | 3 | 1 | 1 | 8 |
| 3 | 8 | 8 | 3 | 3 | 22 |
| 4 | 22 | 22 | 8 | 8 | 60 |
| 5 | 60 | 60 | 22 | 22 | 164 |
| 6 | 164 | 164 | 60 | 60 | 448 |
| 7 | 448 | 448 | 164 | 164 | 1224 |
| 8 | 1224 | 1224 | 448 | 448 | 3344 |
| 9 | 3344 | 3344 | 1224 | 1224 | 9136 |
| 10 | 9136 | 9136 | 3344 | 3344 | 24960 |

Even b's count = E₀ + A₀ = 9136 + 3344 = **12480**

## Part b) Lattice paths (0,0)→(7,5) avoiding (2,2), (4,1), (5,4)

Total paths: $\binom{12}{5} = 792$

Using inclusion-exclusion:
- $|A|$ (through (2,2)): $\binom{4}{2}\binom{8}{3} = 6×56 = 336$
- $|B|$ (through (4,1)): $\binom{5}{1}\binom{7}{4} = 5×35 = 175$
- $|C|$ (through (5,4)): $\binom{9}{4}\binom{3}{1} = 126×3 = 378$
- $|A∩B| = 0$ (can't go from (2,2) to (4,1) — requires going down)
- $|A∩C|$: $6×\binom{5}{2}×3 = 180$
- $|B∩C|$: $5×\binom{4}{3}×3 = 60$
- $|A∩B∩C| = 0$

$|A∪B∪C| = 336+175+378-0-180-60+0 = 649$

Answer: $792 - 649 = \textbf{143}$

## Part c) Ordered sums of 1, 3, 4 totaling 20

Recurrence: $f(n) = f(n-1) + f(n-3) + f(n-4)$, $f(0)=1$

Computing sequentially: f(1)=1, f(2)=1, f(3)=2, f(4)=4, f(5)=6, f(6)=9, f(7)=15, f(8)=25, f(9)=40, f(10)=64, f(11)=104, f(12)=169, f(13)=273, f(14)=441, f(15)=714, f(16)=1156, f(17)=1870, f(18)=3025, f(19)=4895, f(20)=**7921**

## Part d) Subsets of {1,...,15}, no two consecutive, sum ≡ 0 (mod 7)

Using DP with state (i, prev_picked, sum_mod_7), verified total = $F_{17}$ = 1597 at each step:

Final residue distribution: [229, 229, 228, 227, 228, 228, 228], summing to 1597 ✓

Answer: **229**

```json
{"a": 12480, "b": 143, "c": 7921, "d": 229}
```