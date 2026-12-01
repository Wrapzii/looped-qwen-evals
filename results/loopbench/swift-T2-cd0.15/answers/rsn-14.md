

# Solving LOOP + PROBE = BUFFER

## Setting Up the Column Addition

Aligning the numbers by place value:

```
        L  O  O  P
     P  R  O  B  E
  B  U  F  F  E  R
```

This gives me six column equations (right to left) with carries c1–c5.

## Key Deductions

**Column 5:** The carry c5 = B. Since B is a leading digit (≠ 0) and a carry is at most 1, **B = 1**.

**Column 4:** P + c4 = U + 10. Since P ≤ 9 and c4 ≤ 2, we get U ≤ 1. Since B = 1, **U = 0**, and P + c4 = 10, giving P = 9 (c4=1) or P = 8 (c4=2).

**Trying P = 9, c4 = 1:**

- **Column 0:** 9 + E = R + 10c₁. This forces c₁ = 1, so **R = E − 1**.
- **Column 1:** O + 1 + 1 = E + 10c₂. With c₂ = 0: **E = O + 2**, so R = O + 1.
- **Column 2:** 2O + 0 = F + 10c₃. With c₃ = 1: **F = 2O − 10**.
- **Column 3:** L + R + 1 = F + 10 → **L = O − 2**.

## Finding O

Testing values (avoiding 0, 1, 9):

| O | L | E | R | F | Valid? |
|---|---|---|---|---|--------|
| 2 | 0 | 4 | 3 | −6 | ✗ (L=0=U) |
| 3 | 1 | 5 | 4 | −4 | ✗ (L=1=B) |
| 4 | 2 | 6 | 5 | 8 | ✗ (col 3 fails) |
| 5 | 3 | 7 | 6 | 0 | ✗ (F=0=U) |
| **6** | **4** | **8** | **7** | **2** | **✓** |

## Verification

```
   4 6 6 9
+ 9 7 6 1 8
-----------
1 0 2 2 8 7
```

**4669 + 97618 = 102287** ✓

All eight letters map to distinct digits {0,1,2,4,6,7,8,9}, and no leading digit is zero. ✓

```json
{"B": 1, "E": 8, "F": 2, "L": 4, "O": 6, "P": 9, "R": 7, "U": 0}
```