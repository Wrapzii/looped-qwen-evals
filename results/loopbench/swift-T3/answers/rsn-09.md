

# Estimating the Five Quantities

## a) Decimal digits of 500!

Using Stirling's formula: log₁₀(500!) ≈ 500·log₁₀(500/e) + ½log₁₀(2π·500) + 1/(12·500·ln10)

= 500(2.69897 − 0.43429) + ½(3.49722) + 0.00038
= 1132.34 + 1.749 + 0.0004 ≈ **1134.09**

Digits = ⌊1134.09⌋ + 1 = **1135**

## b) Σ 1/√k for k = 1 to 1,000,000

Using the asymptotic expansion: Σ k^(−1/2) = 2√n + ζ(1/2) + 1/(2√n) + …

= 2(1000) + (−1.46035) + 0.0005 ≈ **1998.54**

## c) Smallest n with n! > 10¹⁰⁰

- log₁₀(69!) ≈ 98.2 → 69! ≈ 10⁹⁸·² < 10¹⁰⁰
- log₁₀(70!) ≈ 100.08 → 70! ≈ 10¹⁰⁰·⁰⁸ > 10¹⁰⁰

Answer: **70**

## d) Birthday problem – 40 people

P(no match) = ∏_{k=0}^{39}(1 − k/365)

ln P = Σ ln(1−k/365) ≈ −780/365 − 20540/(2·365²) − 608400/(3·365³) ≈ −2.2183

P(no match) ≈ e^(−2.2183) ≈ 0.1088

P(at least one match) ≈ 1 − 0.1088 ≈ **0.8912**

## e) Squarefree integers in 1…1,000,000

Count = n/ζ(2) + O(√n) = 1,000,000 × 6/π² ≈ 1,000,000 × 0.607927 ≈ **607,927**

```json
{"a": 1135, "b": 1998.54, "c": 70, "d": 0.8912, "e": 607927}
```