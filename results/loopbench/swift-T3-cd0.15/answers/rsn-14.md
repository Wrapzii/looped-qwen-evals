

# Solving LOOP + PROBE = BUFFER

## Setting Up the Column Equations

Aligning the addition:

```
      L  O  O  P
   P  R  O  B  E
   ----------------
B  U  F  F  E  R
```

Working right-to-left with carries c1–c5:

| Column | Equation |
|--------|----------|
| 0 (units) | P + E = R + 10·c1 |
| 1 (tens) | O + B + c1 = E + 10·c2 |
| 2 (hundreds) | O + O + c2 = F + 10·c3 |
| 3 (thousands) | L + R + c3 = F + 10·c4 |
| 4 (10-thousands) | P + c4 = U + 10·c5 |
| 5 (100-thousands) | c5 = B |

## Step-by-Step Deduction

**Column 5:** B = c5, and B ≠ 0 (leading digit), so **B = 1**, c5 = 1.

**Column 4:** P + c4 = U + 10. Since P ≤ 9, we need c4 = 1, giving **P = 9, U = 0**.

**Column 0:** 9 + E = R + 10·c1. If c1 = 0 then R = 9+E > 9 (impossible). So c1 = 1, giving **R = E − 1**.

**Column 1:** O + 1 + 1 = E + 10·c2 → O + 2 = E + 10·c2.
- If c2 = 0: E = O+2, R = O+1.
- If c2 = 1: E = O−8, R = O−9 → forces O = 9 = P (contradiction).

So **c2 = 0, E = O+2, R = O+1**.

**Column 2:** 2O = F + 10·c3.
- c3 = 0 → F = 2O, then Column 3 gives L = O+9 → O = 0 = U (contradiction).
- c3 = 1 → F = 2O−10, then Column 3: L + O+1 + 1 = 2O−10+10 → **L = O−2**.

**Finding O:** Need O ≥ 5 (so F ≥ 0), O ≤ 9, and all digits distinct from {0, 1, 9}.

| O | L | R | E | F | Valid? |
|---|---|---|---|---|--------|
| 5 | 3 | 6 | 7 | 0 | F = 0 = U ✗ |
| **6** | **4** | **7** | **8** | **2** | **All distinct ✓** |
| 7 | 5 | 8 | 9 | 4 | E = 9 = P ✗ |
| 8+ | – | – | 10+ | – | E > 9 ✗ |

## Verification

```
   4 6 6 9
+ 9 7 6 1 8
-----------
1 0 2 2 8 7
```

4669 + 97618 = **102287** ✓

All eight letters map to distinct digits, and no number has a leading zero.

```json
{"B": 1, "E": 8, "F": 2, "L": 4, "O": 6, "P": 9, "R": 7, "U": 0}
```