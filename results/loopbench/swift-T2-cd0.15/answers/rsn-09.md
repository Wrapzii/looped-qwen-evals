

# Estimating the Five Quantities

## a) Decimal digits of 500!

Using Stirling's approximation: log₁₀(500!) ≈ 500·log₁₀(500/e) + ½log₁₀(2π·500)
= 500·(2.69897 − 0.43429) + ½·log₁₀(3141.6)
= 1132.34 + 1.75 ≈ **1134.10**

Digits = ⌊1134.10⌋ + 1 = **1135**

## b) Σ 1/√k for k = 1…1,000,000

Using the asymptotic: Σ ≈ 2√N + ζ(½) + 1/(2√N)
= 2000 − 1.46035 + 0.0005 ≈ **1998.54**

## c) Smallest n with n! > 10¹⁰⁰

- log₁₀(69!) ≈ 98.23 → 69! ≈ 4.2×10⁹⁸ < 10¹⁰⁰
- log₁₀(70!) ≈ 100.08 → 70! ≈ 1.2×10¹⁰⁰ > 10¹⁰⁰

Answer: **70**

## d) Birthday problem – 40 people, 365 days

P(all distinct) = ∏_{k=0}^{39}(1 − k/365)

ln P ≈ −780/365 − 20540/(2·365²) − 608400/(3·365³) − … ≈ −2.2185

P(at least one match) = 1 − e^{−2.2185} ≈ 1 − 0.1088 ≈ **0.8912**

## e) Squarefree integers in 1…1,000,000

Count ≈ N · 6/π² = 1,000,000 × 0.607927 ≈ **607,927**

(The O(√N) error ≈ 1000 gives ~0.16% worst-case, but actual deviation is well under 0.05%.)

```json
{"a": 1135, "b": 1998.54, "c": 70, "d": 0.8912, "e": 607927}
```