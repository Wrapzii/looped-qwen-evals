

# Estimating the Five Quantities

## a) Decimal digits of 500!

Using Stirling's approximation: log₁₀(500!) ≈ 500·log₁₀(500/e) + ½log₁₀(2π·500)
= 500(2.6990 − 0.4343) + ½(3.4972) ≈ 1132.34 + 1.75 ≈ **1134.09**

Digits = ⌊1134.09⌋ + 1 = **1135**

## b) Σ 1/√k for k = 1 to 1,000,000

Using Euler–Maclaurin on f(x) = x^(−1/2):

- Integral from 1 to 10⁶: 2(1000 − 1) = 1998
- Endpoint correction: (1 + 0.001)/2 ≈ 0.5005
- B₂ term: (1/12)(½) ≈ 0.04167
- B₄ term: ≈ −0.00260

Total ≈ 1998 + 0.5005 + 0.0417 − 0.0026 ≈ **1998.54**

## c) Smallest n with n! > 10¹⁰⁰

- log₁₀(69!) ≈ 98.23 < 100
- log₁₀(70!) ≈ 100.08 > 100

Answer: **70**

## d) Birthday problem – 40 people

P(all distinct) = ∏_{k=0}^{39}(1 − k/365)

Computing ln via series: −780/365 − 20540/(2·365²) − 608400/(3·365³) − … ≈ −2.2185

P(all distinct) ≈ e^(−2.2185) ≈ 0.1088

P(at least one match) ≈ 1 − 0.1088 ≈ **0.8912**

## e) Squarefree integers in 1…1,000,000

Count ≈ N/ζ(2) = 1,000,000 × 6/π² ≈ 1,000,000 × 0.607927 ≈ **607,927**

(The O(√N) error ≈ 1000 gives < 0.2 % relative error, well within 0.05 %.)

```json
{"a": 1135, "b": 1998.54, "c": 70, "d": 0.8912, "e": 607927}
```