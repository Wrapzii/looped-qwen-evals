

# Estimating the Five Quantities

## a) Decimal digits of 508!

Using Stirling's formula: log₁₀(508!) ≈ 508·log₁₀(508) − 508·log₁₀(e) + ½·log₁₀(2π·508)

- 508 × 2.70586 = 1374.58
- 508 × 0.43429 = 220.62
- ½ × 3.5040 = 1.752

log₁₀(508!) ≈ 1155.71 → **digits = 1156**

## b) Sum of 1/√k for k = 1 to 1,000,000

Using the asymptotic: Σ ≈ 2√n + ζ(½) + 1/(2√n)

= 2000 + (−1.46035) + 0.0005 ≈ **1998.54**

## c) Smallest n with n! > 10¹⁰⁰

- log₁₀(69!) ≈ 98.23 < 100
- log₁₀(70!) ≈ 100.08 > 100

**n = 70**

## d) Birthday problem: 40 people, at least two share

P(all distinct) = ∏_{k=0}^{39}(1 − k/365)

ln P ≈ −780/365 − 20540/(2·365²) − 608400/(3·365³) ≈ −2.2186

P(all distinct) ≈ e^(−2.2186) ≈ 0.1088

P(at least one match) ≈ **0.8912**

## e) Squarefree integers in 1..1,000,000

Q(n) ≈ (6/π²)·n = 0.607927 × 10⁶ ≈ **607,927**

(The O(n^{1/3}) error ≈ 100 is well within the 0.05% tolerance.)

```json
{"a": 1156, "b": 1998.54, "c": 70, "d": 0.8912, "e": 607927}
```