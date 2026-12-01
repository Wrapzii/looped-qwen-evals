

# Token Game on Positions 0–6

## Setting Up the Equations

Let $p_i$ = probability of ending at 6 from position $i$, and $E_i$ = expected steps to finish from position $i$.

**Boundary conditions:** $p_0 = 0$, $p_6 = 1$, $E_0 = E_6 = 0$.

**Transition equations** (for $i \neq 3$):
$$p_i = \tfrac{2}{5}p_{i+1} + \tfrac{2}{5}p_{i-1} + \tfrac{1}{5}p_i \implies p_i = \tfrac{1}{2}p_{i+1} + \tfrac{1}{2}p_{i-1}$$

**Trapdoor at 3:**
$$p_3 = \tfrac{2}{5}p_4 + \tfrac{2}{5}p_2$$

## Part (a): Solving for $p_2$

Solving the system of 5 linear equations:

| Position | Value |
|----------|-------|
| $p_1$ | $p_2/2$ |
| $p_3$ | $3p_2/2$ |
| $p_4$ | $11p_2/4$ |
| $p_5$ | $4p_2$ |

Substituting $p_5 = \frac{1}{2} + \frac{1}{2}p_4$ gives:

$$4p_2 = \frac{1}{2} + \frac{11}{8}p_2 \implies \frac{21}{8}p_2 = \frac{1}{2} \implies \boxed{p_2 = \frac{4}{21}}$$

## Part (b): Solving for $E_2$

The expected-step equations (each adds 1 step plus the continuation):

- $E_1 = \frac{5}{4} + \frac{1}{2}E_2$
- $E_2 = \frac{5}{4} + \frac{1}{2}E_3 + \frac{1}{2}E_1$
- $E_3 = 1 + \frac{2}{5}E_4 + \frac{2}{5}E_2$
- $E_4 = \frac{5}{4} + \frac{1}{2}E_5 + \frac{1}{2}E_3$
- $E_5 = \frac{5}{4} + \frac{1}{2}E_4$

Solving sequentially:
- $E_5 = \frac{5}{2} + \frac{1}{3}E_3$
- $E_4 = \frac{5}{2} + \frac{2}{3}E_3$
- $E_3 = \frac{21}{11} + \frac{6}{11}E_2$
- $E_2 = \frac{5}{2} + \frac{2}{3}E_3$

Substituting $E_3$ into the last:

$$E_2 = \frac{5}{2} + \frac{2}{3}\!\left(\frac{21}{11} + \frac{6}{11}E_2\right) = \frac{5}{2} + \frac{14}{11} + \frac{4}{11}E_2$$

$$\frac{7}{11}E_2 = \frac{83}{22} \implies \boxed{E_2 = \frac{83}{14}}$$

## Part (c): $p_5$

From the system: $p_5 = 4p_2 = 4 \cdot \frac{4}{21} = \boxed{\frac{16}{21}}$

```json
{"p_win_from2": "4/21", "expected_steps_from2": "83/14", "p_win_from5": "16/21"}
```