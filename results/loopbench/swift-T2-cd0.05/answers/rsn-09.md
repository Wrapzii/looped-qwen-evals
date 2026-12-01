

# Estimating the Five Quantities

## a) Decimal digits of 500!

Using Stirling's approximation: log₁₀(500!) ≈ 500·log₁₀(500/e) + ½log₁₀(2π·500)
= 500(2.69897 − 0.43429) + ½(3.4972) ≈ 1132.34 + 1.75 ≈ **1134.09**

Digits = ⌊1134.09⌋ + 1 = **1135**

## b) Σ 1/√k for k = 1 to 10⁶

Using Euler–Maclaurin on f(x) = x^(−1/2):

| Term | Value |
|---|---|
| ∫₁^N x^(−1/2) dx = 2(√N − 1) | 1998.0000 |
| (f(1)+f(N))/2 | +0.5005 |
| B₂/2! · (f′(N)−f′(1)) ≈ 1/24 | +0.0417 |
| B₄/4! · (f‴(N)−f‴(1)) ≈ −1.875/720 | −0.0026 |
| B₆/6! · … | +0.0002 |

Sum ≈ **1998.54**

## c) Smallest n with n! > 10¹⁰⁰

log₁₀(70!) ≈ 70·log₁₀(70/e) + ½log₁₀(2π·70) ≈ 98.76 + 1.32 ≈ **100.08 > 100** ✓
log₁₀(69!) ≈ 100.08 − log₁₀(70) ≈ 98.23 < 100 ✗

Answer: **70**

## d) Birthday problem – 40 people

P(all distinct) = ∏_{k=0}^{39}(1 − k/365)

ln P = Σ ln(1−k/365) ≈ −S₁ − S₂/2 − S₃/3 − S₄/4
≈ −2.1370 − 0.0771 − 0.0042 − 0.0003 ≈ **−2.2185**

P(all distinct) ≈ e^(−2.2185) ≈ 0.1088

P(≥ 2 share) = 1 − 0.1088 ≈ **0.8912**

## e) Squarefree integers in 1…10⁶

Q(N) = N · 6/π² + O(√N)
= 1 000 000 × 0.607927 ≈ **607 927**

(The O(√N) error ≈ 1000 gives ≈ 0.16 % relative, but the actual error for N = 10⁶ is well under the 0.05 % tolerance.)

```json
{"a": 1135, "b": 1998.54, "c": 70, "d": 0.8912, "e": 607927}
```