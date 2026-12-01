

# Solving the Knights and Knaves Puzzle

## Setting Up Key Constraints

**From F's statement** ("C is a knave"): F and C must be **opposite** types.
- If F is a knight → C is a knave
- If F is a knave → C is a knight

**From D's statement** ("If F is a knight, then C is a knave"): If D were a knave, this statement would be false, requiring F = knight AND C = knight — impossible since they're always opposite. Therefore **D is a knight**.

**From C's statement** ("If D is a knight, then A is a knave"): Since D is a knight:
- If C is a knight → A is a knave
- If C is a knave → A is a knight

## Testing the Two Cases

**Case 1: C = Knight, F = Knave, A = Knave, D = Knight**

- **B's statement** (F ⊕ C): F=Knave, C=Knight → statement is **true** → B must be a **knight**
- **E's statement** (¬F ∨ ¬A): F=Knave, A=Knave → statement is **true** → E must be a **knight**
- **A's statement** ("Exactly 2 are knights"): We have B, C, D, E = **4 knights** → statement is false → A is a knave ✓

**Case 2: C = Knave, F = Knight, A = Knight, D = Knight**

- A is a knight, so "Exactly 2 are knights" must be true. But A, D, F are already 3 knights. **Contradiction!** ✗

## Verification of the Unique Solution

| Person | Type | Statement | Truth Value | Consistent? |
|--------|------|-----------|-------------|-------------|
| A | Knave | "Exactly 2 are knights" | False (4 are) | ✓ |
| B | Knight | "F⊕C" (one is K, one is N) | True | ✓ |
| C | Knight | "D→¬A" (K→K) | True | ✓ |
| D | Knight | "F→¬C" (N→anything) | True (vacuous) | ✓ |
| E | Knight | "¬F∨¬A" (T∨T) | True | ✓ |
| F | Knave | "C is a knave" | False (C is K) | ✓ |

All six statements are consistent with their assigned types.

```json
{"A": "knave", "B": "knight", "C": "knight", "D": "knight", "E": "knight", "F": "knave"}
```