

# Token Game on Positions 0–6

## Setting Up the Equations

**Win probabilities** (p_i = P(reach 6 | start at i)):

- p_0 = 0, p_6 = 1
- For i ∈ {1,2,4,5}: 2p_i = p_{i+1} + p_{i-1} (the "stay" term cancels)
- For i = 3 (trapdoor): p_3 = (2/5)p_4 + (2/5)p_2

Solving the system:

| Equation | Result |
|----------|--------|
| p_1 = p_2/2 | |
| p_3 = (3/2)p_2 | |
| p_4 = (11/4)p_2 | |
| p_5 = 4p_2 | |
| 2p_5 = 1 + p_4 → 8p_2 = 1 + (11/4)p_2 | (21/4)p_2 = 1 |

$$p_2 = \frac{4}{21}, \qquad p_5 = \frac{16}{21}$$

## Expected Steps (e_i = E[steps to absorb | start at i])

- e_0 = e_6 = 0
- For i ∈ {1,2,4,5}: 4e_i = 5 + 2e_{i+1} + 2e_{i-1}
- For i = 3: e_3 = 1 + (2/5)e_4 + (2/5)e_2

Solving:

- e_5 = (5 + 2e_4)/4
- e_4 = (15 + 4e_3)/6
- e_2 = (15 + 4e_3)/6  (symmetric with e_4)
- e_3 = 1 + (4/5)·(15 + 4e_3)/6 → (7/15)e_3 = 3 → **e_3 = 45/7**

$$e_2 = \frac{15 + 4\cdot\frac{45}{7}}{6} = \frac{285}{42} = \frac{95}{14}$$

## Results

| Quantity | Value |
|----------|-------|
| P(win from 2) | 4/21 |
| E[steps from 2] | 95/14 |
| P(win from 5) | 16/21 |

```json
{"p_win_from2": "4/21", "expected_steps_from2": "95/14", "p_win_from5": "16/21"}
```