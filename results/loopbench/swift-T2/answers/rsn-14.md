

# Solving LOOP + PROBE = BUFFER

## Setting Up the Column Addition

```
    L O O P
+ P R O B E
-----------
B U F F E R
```

Working right-to-left with carries c₁–c₅:

| Column | Equation |
|--------|----------|
| 0 (units) | P + E = R + 10c₁ |
| 1 (tens) | O + B + c₁ = E + 10c₂ |
| 2 (hundreds) | O + O + c₂ = F + 10c₃ |
| 3 (thousands) | L + R + c₃ = F + 10c₄ |
| 4 (10-thousands) | P + c₄ = U + 10c₅ |
| 5 (100-thousands) | c₅ = B |

## Step-by-Step Deduction

**B = 1:** Since a 4-digit + 5-digit = 6-digit number, the leading carry c₅ = B must be 1.

**P = 9, U = 0:** From column 4, P + c₄ = U + 10. The only way this works is P = 9, c₄ = 1, U = 0.

**c₁ = 1, R = E − 1:** From column 0, 9 + E = R + 10c₁. Since R ≤ 8, we need c₁ = 1, giving R = E − 1.

**c₂ = 0, E = O + 2:** From column 1, O + 2 = E + 10c₂. c₂ = 1 forces E = 0 (conflicts with U), so c₂ = 0.

**c₃ = 1, F = 2O − 10, L = O − 2:** Substituting R = O + 1 into columns 2 and 3, c₃ = 0 gives L = O + 9 (impossible), so c₃ = 1.

**O = 6:** Testing O ∈ {5,6,7,8}:
- O=5 → F=0 (conflicts with U)
- O=6 → F=2, E=8, R=7, L=4 ✓
- O=7 → E=9 (conflicts with P)
- O=8 → E=10 (not a digit)

## Verification

```
  4 6 6 9
+ 9 7 6 1 8
-----------
1 0 2 2 8 7
```

4669 + 97618 = **102287** ✓

All eight digits {0,1,2,4,6,7,8,9} are distinct, and no number has a leading zero.

```json
{"B": 1, "E": 8, "F": 2, "L": 4, "O": 6, "P": 9, "R": 7, "U": 0}
```