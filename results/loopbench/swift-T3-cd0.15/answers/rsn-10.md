

# Token Game on Positions 0–6

## Setting Up the System

Let $p_i$ = probability of eventually reaching 6 from position $i$, and $E_i$ = expected steps to absorption from position $i$.

**Boundary conditions:** $p_0 = 0,\; p_6 = 1,\; E_0 = E_6 = 0$

**Transition equations** (positions 1,2,4,5 use "stay" with prob 1/5; position 3 uses "trapdoor to 0" with prob 1/5):

| $i$ | $p_i$ equation | $E_i$ equation |
|---|---|---|
| 1 | $p_1=\tfrac12 p_2$ | $E_1=\tfrac54+\tfrac12 E_2$ |
| 2 | $p_2=\tfrac12 p_3+\tfrac12 p_1$ | $E_2=\tfrac54+\tfrac12 E_3+\tfrac12 E_1$ |
| 3 | $p_3=\tfrac25 p_4+\tfrac25 p_2$ | $E_3=1+\tfrac25 E_4+\tfrac25 E_2$ |
| 4 | $p_4=\tfrac12 p_5+\tfrac12 p_3$ | $E_4=\tfrac54+\tfrac12 E_5+\tfrac12 E_3$ |
| 5 | $p_5=\tfrac12+\tfrac12 p_4$ | $E_5=\tfrac54+\tfrac12 E_4$ |

## Solving for Win Probabilities

Substituting sequentially from the boundaries inward:

- $p_5 = \tfrac12 + \tfrac12 p_4$
- $p_4 = \tfrac13 + \tfrac23 p_3$
- $p_3 = \tfrac{6}{11}p_4$
- $p_2 = \tfrac23 p_3$

Solving the coupled system:

$$p_4 = \frac{11}{21},\quad p_3 = \frac{2}{7},\quad p_2 = \frac{4}{21},\quad p_5 = \frac{16}{21}$$

## Solving for Expected Steps

Substituting the $E_i$ equations:

- $E_5 = \tfrac54 + \tfrac12 E_4$
- $E_4 = \tfrac53 + \tfrac23 E_3$
- $E_3 = \tfrac{25}{11} + \tfrac{6}{11}E_2$
- $E_2 = \tfrac{105}{44} + \tfrac{23}{44}E_2 + \tfrac12 E_1$
- $E_1 = \tfrac54 + \tfrac12 E_2$

Solving: $E_2 = \frac{265}{42}$ (and $E_3=\frac{40}{7},\; E_4=\frac{115}{21},\; E_5=\frac{335}{84}$).

## Results

| Quantity | Value |
|---|---|
| P(win from 2) | 4/21 |
| E[steps from 2] | 265/42 |
| P(win from 5) | 16/21 |

```json
{"p_win_from2": "4/21", "expected_steps_from2": "265/42", "p_win_from5": "16/21"}
```