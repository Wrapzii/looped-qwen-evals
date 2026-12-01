

# Solving LOOP + PROBE = BUFFER

## Setting Up the Column Addition

```
      L O O P
+   P R O B E
--------------
  B U F F E R
```

Aligning by column (right to left):

| Column | Equation |
|--------|----------|
| 0 (units) | P + E = R + 10·c₁ |
| 1 (tens) | O + B + c₁ = E + 10·c₂ |
| 2 (hundreds) | O + O + c₂ = F + 10·c₃ |
| 3 (thousands) | L + R + c₃ = F + 10·c₄ |
| 4 (10-thousands) | P + c₄ = U + 10·c₅ |
| 5 (100-thousands) | c₅ = B |

## Key Deductions

**B = 1** (the only possible carry into a new 6th digit).

**Column 4:** P + c₄ = U + 10. Since P ≤ 9, we need c₄ = 1, giving **P = 9, U = 0**.

**Column 0:** 9 + E = R + 10·c₁. Since R ≤ 9, c₁ must be 1, so **R = E − 1**.

**Column 1:** O + 1 + 1 = E + 10·c₂ → O + 2 = E + 10·c₂.

Trying **c₂ = 0**: E = O + 2, so R = O + 1.

**Column 2 (c₃ = 1):** F = 2O − 10.
**Column 3:** L + R + 1 = F + 10 → L = O − 2.

## Finding O

All of L, R, E, F must be distinct digits not in {0, 1, 9}:

| O | L | R | E | F | Valid? |
|---|---|---|---|---|--------|
| 5 | 3 | 6 | 7 | 0 | ✗ (F = U = 0) |
| 6 | 4 | 7 | 8 | 2 | ✓ |
| 7 | 5 | 8 | 9 | 4 | ✗ (E = P = 9) |

**O = 6** is the unique solution.

## Verification

```
    4 6 6 9
+ 9 7 6 1 8
------------
1 0 2 2 8 7
```

4669 + 97618 = **102287** ✓

All digits {0,1,2,4,6,7,8,9} are distinct, and no number has a leading zero. ✓

```json
{"B": 1, "E": 8, "F": 2, "L": 4, "O": 6, "P": 9, "R": 7, "U": 0}
```