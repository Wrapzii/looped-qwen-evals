

# Estimating the Five Quantities

## a) Decimal digits of 500!

Using Stirling's approximation:
log₁₀(500!) ≈ 500·log₁₀(500/e) + ½·log₁₀(2π·500)
= 500(2.69897 − 0.43429) + ½(3.4972)
= 1132.34 + 1.75 ≈ **1134.09**

Digits = ⌊1134.09⌋ + 1 = **1135**

## b) Σ 1/√k for k = 1 to 10⁶

Euler–Maclaurin:
- ∫₁^{10⁶} x^{-1/2} dx = 2(1000−1) = 1998
- (f(1)+f(N))/2 = (1+0.001)/2 = 0.5005
- B₂ term: (1/24)(½) ≈ 0.02083
- B₄ term: ≈ −0.00011

Total ≈ **1998.52**

## c) Smallest n with n! > 10¹⁰⁰

- log₁₀(69!) ≈ 98.23 → 69! < 10¹⁰⁰
- log₁₀(70!) ≈ 100.08 → 70! > 10¹⁰⁰

Answer: **70**

## d) Birthday problem, 40 people

ln P(all distinct) = Σ₀³⁹ ln(1 − k/365)
≈ −2.1370 − 0.0771 − 0.0042 ≈ −2.2182

P(all distinct) ≈ e^{−2.2182} ≈ 0.1088

P(≥ 2 share) = 1 − 0.1088 ≈ **0.8912**

## e) Squarefree integers in 1…10⁶

Q(N) = N/ζ(2) + O(√N) = N·6/π² + O(√N)
= 10⁶ × 0.607927 ≈ **607 927**

```json
{"a": 1135, "b": 1998.52, "c": 70, "d": 0.8912, "e": 607927}
```