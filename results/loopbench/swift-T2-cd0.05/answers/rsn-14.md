

# Solving LOOP + PROBE = BUFFER

## Setting Up the Addition

```
    L O O P
+ P R O B E
-----------
B U F F E R
```

Aligning by column (right to left), with carries c1–c5:

| Column | Equation |
|--------|----------|
| 0 (units) | P + E = R + 10·c1 |
| 1 (tens) | O + B + c1 = E + 10·c2 |
| 2 (hundreds) | O + O + c2 = F + 10·c3 |
| 3 (thousands) | L + R + c3 = F + 10·c4 |
| 4 (ten-thousands) | P + c4 = U + 10·c5 |
| 5 (hundred-thousands) | c5 = B |

## Key Deductions

- **B = 1**: c5 is a carry (0 or 1), and B ≠ 0 (leading digit), so c5 = 1, B = 1.
- **U = 0**: From column 4, P + c4 = U + 10. Since P ≤ 9 and c4 ≤ 2, U ≤ 1. With B = 1, U = 0.
- **P = 9, c4 = 1**: From P + c4 = 10, and P = 8, c4 = 2 leads to F = 0 = U (contradiction).
- **c1 = 1, R = E − 1**: From 9 + E = R + 10·c1; c1 = 0 forces R = 9 = P (contradiction).
- **c2 = 0, c3 = 1**: Working through the remaining columns gives O = 6, E = 8, R = 7, F = 2, L = 4.

## Verification

```
  4 6 6 9
+ 9 7 6 1 8
-----------
1 0 2 2 8 7
```

**4669 + 97618 = 102287** ✓

All eight letters map to distinct digits, and no leading digit is zero.

```json
{"B": 1, "E": 8, "F": 2, "L": 4, "O": 6, "P": 9, "R": 7, "U": 0}
```