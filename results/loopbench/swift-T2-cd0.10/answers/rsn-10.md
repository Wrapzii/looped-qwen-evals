

# Token Game on Positions 0–6

## Setting Up the System

Let $p_i$ = probability of eventually reaching 6 from position $i$, and $e_i$ = expected steps to absorption from position $i$.

**Absorbing states:** $p_0 = 0,\; p_6 = 1$ and $e_0 = e_6 = 0$.

**Normal positions (1, 2, 4, 5):**
$$p_i = \tfrac{2}{5}p_{i+1} + \tfrac{2}{5}p_{i-1} + \tfrac{1}{5}p_i \;\;\Longrightarrow\;\; 2p_i = p_{i+1} + p_{i-1}$$

**Trapdoor at position 3:**
$$p_3 = \tfrac{2}{5}p_4 + \tfrac{2}{5}p_2 + \tfrac{1}{5}\cdot 0$$

## Solving for Win Probabilities

From the chain of equations:

| Equation | Result |
|---|---|
| $2p_1 = p_2$ | $p_1 = p_2/2$ |
| $2p_2 = p_3 + p_1$ | $p_3 = \tfrac{3}{2}p_2$ |
| $p_3 = \tfrac{2}{5}p_4 + \tfrac{2}{5}p_2$ | $p_4 = \tfrac{11}{4}p_2$ |
| $2p_4 = p_5 + p_3$ | $p_5 = 4p_2$ |
| $2p_5 = 1 + p_4$ | $\tfrac{21}{4}p_2 = 1$ |

$$\boxed{p_2 = \frac{4}{21}}, \qquad p_5 = \frac{16}{21}$$

**Verification:** $2p_2 = \tfrac{8}{21} = p_3+p_1 = \tfrac{6}{21}+\tfrac{2}{21}$ ✓, $2p_5 = \tfrac{32}{21} = 1+p_4 = \tfrac{32}{21}$ ✓

## Solving for Expected Steps

For normal positions: $2e_i = e_{i+1}+e_{i-1}+\tfrac{5}{2}$; for position 3: $e_3 = 1+\tfrac{2}{5}e_4+\tfrac{2}{5}e_2$.

Solving the 5-equation system:

$$e_5 = e_4 + \tfrac{5}{4},\quad e_4 = e_3 + \tfrac{15}{4},\quad e_3 = \tfrac{25}{6}+\tfrac{2}{3}e_2,\quad e_2 = \tfrac{2}{3}e_3 + \tfrac{5}{2}$$

Substituting through:

$$\frac{5}{9}\,e_2 = \frac{95}{18} \;\;\Longrightarrow\;\; \boxed{e_2 = \frac{19}{2}}$$

**Verification:** $e_1=6,\; e_3=\tfrac{21}{2},\; e_4=\tfrac{57}{4},\; e_5=\tfrac{31}{2}$; checking $2e_4 = e_5+e_3+\tfrac{5}{2}$: $\tfrac{57}{2}=\tfrac{57}{2}$ ✓

## Final Answers

```json
{"p_win_from2": "4/21", "expected_steps_from2": "19/2", "p_win_from5": "16/21"}
```