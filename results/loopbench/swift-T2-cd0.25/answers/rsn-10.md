

# Token Walk on Positions 0–6

## Setting Up the Equations

**Win probabilities** $p_i$ = P(absorbed at 6 | start at $i$):

| State | Equation |
|-------|----------|
| $p_0=0,\;p_6=1$ | absorbing |
| $i\in\{1,2,4,5\}$ | $2p_i = p_{i+1}+p_{i-1}$ |
| $i=3$ (trapdoor) | $p_3 = \tfrac{2}{5}p_4+\tfrac{2}{5}p_2$ |

Solving the linear system:

$$p_2=\frac{4}{21},\quad p_3=\frac{6}{21},\quad p_4=\frac{11}{21},\quad p_5=\frac{16}{21}$$

**Expected steps** $e_i$ = E[steps to absorption | start at $i$]:

| State | Equation |
|-------|----------|
| $e_0=e_6=0$ | absorbing |
| $i\in\{1,2,4,5\}$ | $4e_i = 5+2e_{i+1}+2e_{i-1}$ |
| $i=3$ (trapdoor) | $e_3 = 1+\tfrac{2}{5}e_4+\tfrac{2}{5}e_2$ |

Solving:

$$e_3=\frac{45}{7},\quad e_2=e_4=\frac{95}{14},\quad e_1=e_5=\frac{65}{14}$$

All values verified by substituting back into every equation.

## Results

| Quantity | Value |
|----------|-------|
| P(win from 2) | 4/21 |
| E[steps from 2] | 95/14 |
| P(win from 5) | 16/21 |

```json
{"p_win_from2": "4/21", "expected_steps_from2": "95/14", "p_win_from5": "16/21"}
```