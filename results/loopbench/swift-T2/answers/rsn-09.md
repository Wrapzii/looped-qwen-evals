

# Estimating the Five Quantities

## a) Decimal digits of 500!

Using Stirling's formula: log₁₀(500!) ≈ 500·log₁₀(500/e) + ½log₁₀(2π·500)
= 500(2.69897 − 0.43429) + ½(3.4972) ≈ 1132.34 + 1.75 ≈ **1134.09**

Digits = ⌊1134.09⌋ + 1 = **1135**

## b) Σ 1/√k for k = 1 to 1,000,000

Using the Euler–Maclaurin / zeta-function asymptotic:

Σ ≈ 2√N + ζ(½) + 1/(2√N) = 2000 − 1.46035 + 0.0005 ≈ **1998.54**

## c) Smallest n with n! > 10¹⁰⁰

- log₁₀(69!) ≈ 98.2 < 100
- log₁₀(70!) ≈ 100.08 > 100

Answer: **70**

## d) Birthday problem – 40 people, 365 days

P(all distinct) = ∏_{k=0}^{39}(1 − k/365)

Computing ln via the series −Σ xᵏ/k:
ln P ≈ −2.1370 − 0.0771 − 0.0042 − 0.0003 ≈ −2.2185

P(all distinct) ≈ e^{−2.2185} ≈ 0.1088

P(at least one match) = 1 − 0.1088 ≈ **0.8912**

## e) Squarefree integers in 1 … 1,000,000

Q(N) = N · 6/π² + O(N^{1/3})
= 1,000,000 × 0.607927 ≈ **607 927**

(The O(N^{1/3}) ≈ 100 error is well within the 0.05 % ≈ 304 tolerance.)

```json
{"a": 1135, "b": 1998.54, "c": 70, "d": 0.8912, "e": 607927}
```