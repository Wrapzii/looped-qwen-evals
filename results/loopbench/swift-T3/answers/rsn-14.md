

# Solving LOOP + PROBE = BUFFER

## Setting Up the Column Arithmetic

Aligning the addition:

```
      L  O  O  P
   P  R  O  B  E
-----------------
B  U  F  F  E  R
```

This gives me six column equations (right to left) with carries c1–c5.

## Key Deductions

**Column 5:** The only source of the hundred-thousands digit is the carry c5, so **B = c5 = 1**.

**Column 4:** P + c4 = U + 10. Since P ≤ 9 and c4 ≤ 2, we get U ≤ 1. Since B = 1, **U = 0**, and P + c4 = 10.

This gives two sub-cases: (P=9, c4=1) or (P=8, c4=2).

**Case P=8, c4=2:** Column 3 requires L+R+c3 = F+20, forcing F=0, which conflicts with U=0. ✗

**Case P=9, c4=1:** Proceeding through the columns:

- **Column 0:** 9+E = R+10·c1 → c1=1, **R = E−1**
- **Column 1:** O+2 = E+10·c2 → c2=0, **E = O+2**
- **Column 2:** 2O = F+10·c3
- **Column 3:** L+O+2 = 2O−10+10 → **L = O−2**

Testing O ∈ {5,6,7} (satisfying all digit constraints):

| O | L | F | R | E | Conflict? |
|---|---|---|---|---|-----------|
| 5 | 3 | 0 | 6 | 7 | F=0=U ✗ |
| **6** | **4** | **2** | **7** | **8** | **All distinct ✓** |
| 7 | 5 | 4 | 8 | 9 | E=9=P ✗ |

## Verification

```
  4 6 6 9
9 7 6 1 8
---------
1 0 2 2 8 7
```

**4669 + 97618 = 102287** ✓

All eight digits {0,1,2,4,6,7,8,9} are distinct, and no leading digit is zero. ✓

```json
{"B": 1, "E": 8, "F": 2, "L": 4, "O": 6, "P": 9, "R": 7, "U": 0}
```