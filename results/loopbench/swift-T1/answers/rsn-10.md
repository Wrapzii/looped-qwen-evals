

Let \(p_i\) be the probability of eventually ending at 6 from position \(i\), and \(E_i\) the expected number of steps until absorption.

For \(p_i\):
\[
p_0=0,\quad p_6=1
\]
\[
p_1=\frac25p_2+\frac15p_1,\quad
p_2=\frac25p_3+\frac25p_1+\frac15p_2
\]
\[
p_3=\frac25p_4+\frac25p_2
\]
\[
p_4=\frac25p_5+\frac25p_3+\frac15p_4,\quad
p_5=\frac25(1)+\frac25p_4+\frac15p_5
\]
Solving gives:
\[
p_2=\frac{4}{21},\qquad p_5=\frac{16}{21}
\]

For \(E_i\):
\[
E_0=E_6=0
\]
\[
E_1=1+\frac25E_2+\frac15E_1
\]
\[
E_2=1+\frac25E_3+\frac25E_1+\frac15E_2
\]
\[
E_3=1+\frac25E_4+\frac25E_2
\]
\[
E_4=1+\frac25E_5+\frac25E_3+\frac15E_4
\]
\[
E_5=1+\frac25E_4+\frac15E_5
\]
Solving gives:
\[
E_2=\frac{95}{14}
\]

```json
{"p_win_from2": "4/21", "expected_steps_from2": "95/14", "p_win_from5": "16/21"}
```