

# Solving LOOP + PROBE = BUFFER

## Setting Up the Addition

```
    L O O P
+ P R O B E
-----------
B U F F E R
```

## Step-by-Step Deduction

**Column 5 (hundred-thousands):** The carry into this position must equal B. Since BUFFER is 6-digit, B ≠ 0, so **B = 1**.

**Column 4 (ten-thousands):** P + c₄ = U + 10. Since P ≤ 9 and c₄ ≤ 1, we need P + c₄ = 10, giving **P = 9, U = 0, c₄ = 1**.

**Column 0 (units):** 9 + E = R + 10c₁. This forces c₁ = 1 and **R = E − 1**.

**Column 1 (tens):** O + 1 + 1 = E + 10c₂. Testing c₂ = 1 forces O = 9 (conflicts with P), so c₂ = 0, giving **E = O + 2** and **R = O + 1**.

**Column 2 (hundreds):** 2O = F + 10c₃.
- c₃ = 0 → F = 2O, then column 3 gives L = O + 9, forcing O = 0 (conflicts with U).
- c₃ = 1 → **F = 2O − 10**, and column 3 gives **L = O − 2**.

**Finding O:** With B=1, P=9, U=0 already taken, and O ≥ 5:

| O | F=2O−10 | L=O−2 | R=O+1 | E=O+2 | Conflict? |
|---|---------|-------|-------|-------|-----------|
| 5 | 0       | 3     | 6     | 7     | F=0=U ✗   |
| 6 | 2       | 4     | 7     | 8     | ✓ All distinct |
| 7 | 4       | 5     | 8     | 9     | E=9=P ✗   |
| 8 | 6       | 6     | 9     | 10    | F=L ✗     |

Only **O = 6** works.

## Verification

- LOOP = 4669
- PROBE = 97618
- BUFFER = 102287

4669 + 97618 = **102287** ✓

All eight digits {0, 1, 2, 4, 6, 7, 8, 9} are distinct, and no number has a leading zero. ✓

```json
{"B": 1, "E": 8, "F": 2, "L": 4, "O": 6, "P": 9, "R": 7, "U": 0}
```