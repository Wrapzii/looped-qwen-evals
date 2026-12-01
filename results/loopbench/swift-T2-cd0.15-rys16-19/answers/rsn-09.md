

# Estimating the Five Quantities

## a) Decimal digits of 508!

Using Stirling's formula: log₁₀(508!) ≈ 508·log₁₀(508) − 508·log₁₀(e) + ½·log₁₀(2π·508)

- 508 × 2.7059 = 1374.59
- 508 × 0.4343 = 220.62
- ½ × log₁₀(3191.5) = 1.752

log₁₀(508!) ≈ 1155.72 → **digits = ⌊1155.72⌋ + 1 = 1156**

## b) Sum of 1/√k for k = 1 to 1,000,000

By Euler–Maclaurin:
- ∫₁ⁿ x^(−1/2) dx = 2√n − 2 = 1998
- (f(1)+f(n))/2 = 0.5005
- B₂/2! · (f′(n)−f′(1)) ≈ +0.0417
- B₄/4! · (f‴(n)−f‴(1)) ≈ −0.0026
- Higher terms ≈ +0.0002

Sum ≈ **1998.54**

## c) Smallest n with n! > 10¹⁰⁰

- log₁₀(69!) ≈ 98.2 < 100
- log₁₀(70!) ≈ 100.08 > 100

**n = 70**

## d) Birthday problem: 40 people, 365 days

P(at least one match) = 1 − (365·364·…·325)/365⁴⁰

Computing the log: ∑_{k=0}^{39} ln(1−k/365) ≈ −2.2185

P(all distinct) ≈ e^(−2.2185) ≈ 0.1088

P(≥ 1 match) ≈ **0.8912**

## e) Squarefree integers in 1…1,000,000

Q(n) = n · 6/π² + O(√n)

6/π² = 0.607927…

Q(10⁶) ≈ 1,000,000 × 0.607927 = **607,927**

(The correction is O(√n) ≈ O(1000), giving a relative error well under 0.05%.)

```json
{"a": 1156, "b": 1998.54, "c": 70, "d": 0.8912, "e": 607927}
```