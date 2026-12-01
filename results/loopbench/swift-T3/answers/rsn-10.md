

# Token Walk on Positions 0–6

## Setting Up the System

Let $p_i$ = probability of eventually reaching 6 from position $i$, and $e_i$ = expected steps to absorption from position $i$.

**Absorbing states:** $p_0 = 0,\; p_6 = 1$ and $e_0 = e_6 = 0$.

**Transition equations** (positions 1, 2, 4, 5 use "stay" with prob 1/5; position 3 uses "trapdoor to 0" with prob 1/5):

| $i$ | $p_i$ equation | $e_i$ equation |
|---|---|---|
| 1 | $p_1=\tfrac{2}{5}p_2+\tfrac{1}{5}p_1$ | $e_1=1+\tfrac{2}{5}e_2+\tfrac{1}{5}e_1$ |
| 2 | $p_2=\tfrac{2}{5}p_3+\tfrac{2}{5}p_1+\tfrac{1}{5}p_2$ | $e_2=1+\tfrac{2}{5}e_3+\tfrac{2}{5}e_1+\tfrac{1}{5}e_2$ |
| 3 | $p_3=\tfrac{2}{5}p_4+\tfrac{2}{5}p_2$ | $e_3=1+\tfrac{2}{5}e_4+\tfrac{2}{5}e_2$ |
| 4 | $p_4=\tfrac{2}{5}p_5+\tfrac{2}{5}p_3+\tfrac{1}{5}p_4$ | $e_4=1+\tfrac{2}{5}e_5+\tfrac{2}{5}e_3+\tfrac{1}{5}e_4$ |
| 5 | $p_5=\tfrac{2}{5}+\tfrac{2}{5}p_4+\tfrac{1}{5}p_5$ | $e_5=1+\tfrac{2}{5}e_4+\tfrac{1}{5}e_5$ |

## Solving for Probabilities (Part a & c)

Simplifying sequentially:

- $p_1 = \tfrac{1}{2}p_2$
- $p_2 = \tfrac{2}{3}p_3$
- $p_3 = \tfrac{6}{11}p_4$
- $p_4 = \tfrac{11}{16}p_5$
- $p_5 = \tfrac{1}{2}+\tfrac{1}{2}p_4 \;\Longrightarrow\; p_5 = \tfrac{16}{21}$

Back-substituting: $p_4=\tfrac{11}{21},\; p_3=\tfrac{2}{7},\; p_2=\tfrac{4}{21},\; p_1=\tfrac{2}{21}$.

## Solving for Expected Steps (Part b)

Simplifying the $e_i$ system:

- $e_5 = \tfrac{5}{4}+\tfrac{1}{2}e_4$
- $e_4 = \tfrac{5}{2}+\tfrac{2}{3}e_3$
- $e_3 = \tfrac{45}{22}+\tfrac{6}{11}e_2$
- $e_2 = \tfrac{25}{8}+\tfrac{11}{16}e_1$
- $e_1 = \tfrac{5}{4}+\tfrac{1}{2}e_2$

Solving the last two simultaneously:

$$e_1 = \frac{30}{7}, \qquad e_2 = \frac{25}{8}+\frac{11}{16}\cdot\frac{30}{7} = \frac{175+165}{56} = \frac{340}{56} = \frac{85}{14}$$

## Results

| Quantity | Value |
|---|---|
| $p(\text{win} \mid \text{start at 2})$ | $4/21$ |
| $E[\text{steps} \mid \text{start at 2}]$ | $85/14$ |
| $p(\text{win} \mid \text{start at 5})$ | $16/21$ |

```json
{"p_win_from2": "4/21", "expected_steps_from2": "85/14", "p_win_from5": "16/21"}
```