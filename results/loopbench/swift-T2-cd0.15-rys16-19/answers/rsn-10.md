

# Token Game on Positions 0–6

## Setting Up the Equations

Let $p_i$ = probability of ending at 6 from position $i$, and $E_i$ = expected steps to finish from position $i$.

**Boundary conditions:** $p_0 = 0$, $p_6 = 1$, $E_0 = E_6 = 0$.

**For $i \in \{1,2,4,5\}$:**
$$p_i = \tfrac{2}{5}p_{i+1} + \tfrac{2}{5}p_{i-1} + \tfrac{1}{5}p_i \implies 4p_i = 2p_{i+1} + 2p_{i-1}$$

**For $i = 3$ (trapdoor to 0):**
$$p_3 = \tfrac{2}{5}p_4 + \tfrac{2}{5}p_2 + \tfrac{1}{5}\cdot 0$$

## Part (a): Solving for $p_2$

Solving the 5-equation system sequentially:

| Position | Value |
|----------|-------|
| $p_1$ | $\frac{1}{2}p_2$ |
| $p_3$ | $\frac{3}{2}p_2$ |
| $p_4$ | $\frac{11}{4}p_2$ |
| $p_5$ | $4p_2$ |

The closing equation $2p_5 = 1 + p_4$ gives:
$$8p_2 = 1 + \tfrac{11}{4}p_2 \implies \tfrac{21}{4}p_2 = 1 \implies \boxed{p_2 = \frac{4}{21}}$$

## Part (b): Expected Steps from Position 2

Setting up $E_i = 1 + \sum P(\text{next}) E_{\text{next}}$ for each state and solving the 5×5 linear system:

- $E_1 = \frac{5}{4} + \frac{1}{2}E_2$
- $E_2 = \frac{5}{4} + \frac{1}{2}E_3 + \frac{1}{2}E_1$
- $E_3 = 1 + \frac{2}{5}E_4 + \frac{2}{5}E_2$
- $E_4 = \frac{5}{4} + \frac{1}{2}E_5 + \frac{1}{2}E_3$
- $E_5 = \frac{5}{4} + \frac{1}{2}E_4$

Substituting and simplifying yields:
$$\frac{21}{44}E_2 = \frac{249}{88} \implies E_2 = \frac{249}{88}\cdot\frac{44}{21} = \frac{83}{14}$$

## Part (c): $p_5$

From the system above: $p_5 = 4p_2 = 4\cdot\frac{4}{21} = \frac{16}{21}$.

## Final Answer

```json
{"p_win_from2": "4/21", "expected_steps_from2": "83/14", "p_win_from5": "16/21"}
```