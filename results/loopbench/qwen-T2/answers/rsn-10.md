

# Token Game on Positions 0–6

## Setting Up the Equations

Let $p_i$ = probability of ending at 6 from position $i$, and $E_i$ = expected steps to finish from position $i$.

**Boundary conditions:** $p_0=0,\; p_6=1,\; E_0=E_6=0$.

**Win-probability equations** (noting the trapdoor at 3 sends to 0):

| Position | Equation |
|----------|----------|
| 1 | $p_1=\tfrac{2}{5}p_2+\tfrac{1}{5}p_1 \;\Rightarrow\; p_1=\tfrac{1}{2}p_2$ |
| 2 | $p_2=\tfrac{2}{5}p_3+\tfrac{2}{5}p_1+\tfrac{1}{5}p_2 \;\Rightarrow\; p_2=\tfrac{1}{2}p_3+\tfrac{1}{2}p_1$ |
| 3 | $p_3=\tfrac{2}{5}p_4+\tfrac{2}{5}p_2+\tfrac{1}{5}\cdot 0$ |
| 4 | $p_4=\tfrac{2}{5}p_5+\tfrac{2}{5}p_3+\tfrac{1}{5}p_4 \;\Rightarrow\; p_4=\tfrac{1}{2}p_5+\tfrac{1}{2}p_3$ |
| 5 | $p_5=\tfrac{2}{5}(1)+\tfrac{2}{5}p_4+\tfrac{1}{5}p_5 \;\Rightarrow\; p_5=\tfrac{1}{2}+\tfrac{1}{2}p_4$ |

**Solving backwards from position 5:**

$$p_5=\frac{16}{21},\quad p_4=\frac{11}{21},\quad p_3=\frac{2}{7},\quad p_2=\frac{4}{21},\quad p_1=\frac{2}{21}$$

**Verification:** $\tfrac{1}{2}\cdot\tfrac{2}{7}+\tfrac{1}{2}\cdot\tfrac{2}{21}=\tfrac{3}{21}+\tfrac{1}{21}=\tfrac{4}{21}$ ✓

## Expected Steps

The expected-step equations (with the trapdoor at 3 contributing $1+\frac{2}{5}E_4+\frac{2}{5}E_2$):

$$E_2=\tfrac{5}{4}+\tfrac{1}{2}E_3+\tfrac{1}{2}E_1,\quad E_3=1+\tfrac{2}{5}E_4+\tfrac{2}{5}E_2$$

Substituting $E_1=\tfrac{5}{4}+\tfrac{1}{2}E_2$ and $E_4=\tfrac{5}{4}+\tfrac{1}{2}E_5=\tfrac{5}{2}+\tfrac{2}{3}E_3$:

$$E_3=1+\tfrac{2}{5}\!\left(\tfrac{5}{2}+\tfrac{2}{3}E_3\right)+\tfrac{2}{5}\!\left(\tfrac{5}{2}+\tfrac{2}{3}E_3\right)=\tfrac{9}{5}+\tfrac{8}{15}E_3$$

$$\frac{7}{15}E_3=\frac{9}{5}\;\Longrightarrow\; E_3=\frac{27}{7}$$

Then $E_2=\frac{5}{2}+\frac{2}{3}\cdot\frac{27}{7}=\frac{35+36}{14}=\frac{71}{14}$.

## Results

| Quantity | Value |
|----------|-------|
| $p_2$ (win from 2) | $\dfrac{4}{21}$ |
| $E_2$ (expected steps from 2) | $\dfrac{71}{14}$ |
| $p_5$ (win from 5) | $\dfrac{16}{21}$ |

All fractions are in lowest terms (gcd checks: gcd(4,21)=1, gcd(71,14)=1, gcd(16,21)=1).

```json
{"p_win_from2": "4/21", "expected_steps_from2": "71/14", "p_win_from5": "16/21"}
```