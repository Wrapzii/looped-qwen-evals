

# Token Game on Positions 0–6

## Setting Up the Equations

**Win probabilities** (pᵢ = P(reach 6 | start at i)):

| Position | Equation |
|----------|----------|
| 0 | p₀ = 0 |
| 6 | p₆ = 1 |
| 1,2,4,5 | 2pᵢ = pᵢ₊₁ + pᵢ₋₁ (the 1/5 "stay" cancels) |
| 3 (trapdoor) | p₃ = (2/5)p₄ + (2/5)p₂ + (1/5)·0 |

Solving the linear system:

- p₁ = p₂/2
- (3/2)p₂ = p₃
- (11/10)p₂ = (2/5)p₄ → p₄ = (11/4)p₂
- p₅ = 2p₄ − p₃ = 4p₂
- 2p₅ = 1 + p₄ → 8p₂ = 1 + (11/4)p₂ → **(21/4)p₂ = 1**

$$p_2 = \frac{4}{21}, \qquad p_5 = 4p_2 = \frac{16}{21}$$

## Expected Steps (starting at 2)

Let eᵢ = E[steps to absorption | start at i], with e₀ = e₆ = 0.

For normal positions: 4eᵢ = 5 + 2eᵢ₊₁ + 2eᵢ₋₁
For position 3: e₃ = 1 + (2/5)e₄ + (2/5)e₂

Solving the five-equation system:

- e₅ = e₄ + 5/4
- e₄ = e₃ + 15/4
- e₃ = 25/6 + (2/3)e₂
- (3/2)e₂ = e₃ + 15/4

Substituting through:

$$\frac{5}{9}\,e_2 = \frac{95}{18} \;\;\Longrightarrow\;\; e_2 = \frac{19}{2}$$

## Results

| Quantity | Value |
|----------|-------|
| P(win from 2) | 4/21 |
| E[steps from 2] | 19/2 |
| P(win from 5) | 16/21 |

```json
{"p_win_from2": "4/21", "expected_steps_from2": "19/2", "p_win_from5": "16/21"}
```