

Looking at each part carefully:

**a) Decimal digits of 500!**
Using Stirling: log₁₀(500!) = 500·log₁₀(500) − 500·log₁₀(e) + ½·log₁₀(2π·500) + 1/(12·500)
= 1349.485 − 217.147 + 1.749 + 0.000 ≈ 1134.087
Digits = ⌊1134.087⌋ + 1 = **1135**

**b) Σ 1/√k for k = 1 to 10⁶**
Using the asymptotic: 2√N + ζ(½) + 1/(2√N) + …
= 2000 + (−1.46035) + 0.0005 ≈ **1998.54**

**c) Smallest n with n! > 10¹⁰⁰**
log₁₀(69!) ≈ 98.23 < 100
log₁₀(70!) ≈ 100.08 > 100
Answer: **70**

**d) Birthday problem, 40 people**
P(all distinct) = Π_{k=0}^{39}(1 − k/365)
ln P = −Σ(k/365) − Σ(k/365)²/2 − Σ(k/365)³/3 − …
= −(2.1370 + 0.0771 + 0.0042 + 0.0003) ≈ −2.2185
P(all distinct) ≈ e^(−2.2185) ≈ 0.1088
P(at least one match) ≈ **0.8912**

**e) Squarefree integers in 1..10⁶**
Q(N) = (6/π²)·N + O(N^{1/3})
= 0.607927 × 10⁶ ≈ **607927**

```json
{"a": 1135, "b": 1998.54, "c": 70, "d": 0.8912, "e": 607927}
```