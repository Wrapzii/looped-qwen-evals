

# Token Game on Positions 0–6

## Setting Up the Equations

**Win probabilities** (pᵢ = P(reach 6 | start at i)):

| Position | Equation |
|----------|----------|
| 0 | p₀ = 0 |
| 6 | p₆ = 1 |
| 1,2,4,5 | 2pᵢ = pᵢ₊₁ + pᵢ₋₁ (the 1/5 stay cancels) |
| 3 | p₃ = (2/5)p₄ + (2/5)p₂ (trapdoor → 0) |

Solving the linear system:

- p₁ = p₂/2
- p₃ = 3p₂/2
- p₄ = 11p₂/4
- p₅ = 4p₂
- From p₅: 2(4p₂) = 1 + 11p₂/4 → **p₂ = 4/21**

This gives p₅ = **16/21**.

## Expected Steps (eᵢ = E[steps to absorb | start at i])

For normal positions: 4eᵢ = 5 + 2eᵢ₊₁ + 2eᵢ₋₁
For position 3: e₃ = 1 + (2/5)e₄ + (2/5)e₂

Solving the system:

- e₃ = 45/7
- e₂ = e₄ = 5/2 + (2/3)(45/7) = **95/14**
- e₁ = e₅ = 65/14

All equations verified by substitution. ✓

## Results

| Quantity | Value |
|----------|-------|
| P(win from 2) | 4/21 |
| E[steps from 2] | 95/14 |
| P(win from 5) | 16/21 |

```json
{"p_win_from2": "4/21", "expected_steps_from2": "95/14", "p_win_from5": "16/21"}
```