

# Estimating the Five Quantities

## a) Decimal digits of 500!

Using Stirling's formula: $\log_{10}(500!) \approx 500\log_{10}(500/e) + \tfrac{1}{2}\log_{10}(2\pi\cdot500)$

- $500 \times (2.69897 - 0.43429) = 500 \times 2.26468 = 1132.34$
- $\tfrac{1}{2}\log_{10}(3141.6) \approx 1.749$

$\log_{10}(500!) \approx 1134.09$, so digits $= \lfloor 1134.09 \rfloor + 1 = \mathbf{1135}$.

## b) $\sum_{k=1}^{10^6} 1/\sqrt{k}$

Using the asymptotic expansion: $\sum_{k=1}^{n} k^{-1/2} = 2\sqrt{n} + \zeta(1/2) + \frac{1}{2\sqrt{n}} + O(n^{-3/2})$

With $\zeta(1/2) \approx -1.46035$:

$2(1000) + (-1.46035) + 0.0005 \approx \mathbf{1998.54}$

## c) Smallest $n$ with $n! > 10^{100}$

- $\log_{10}(69!) \approx 98.2$ → 69! has 99 digits $< 10^{100}$
- $\log_{10}(70!) \approx 100.08$ → 70! has 101 digits $> 10^{100}$

Answer: $\mathbf{70}$.

## d) Birthday problem, 40 people

$P(\text{at least one match}) = 1 - \frac{365!}{325!\cdot 365^{40}}$

Computing $\ln P(\text{all different}) = \sum_{k=0}^{39}\ln(1-k/365) \approx -2.215$, giving $P(\text{all different})\approx 0.109$.

$P \approx 1 - 0.1088 \approx \mathbf{0.8912}$.

## e) Squarefree integers in 1…1,000,000

$Q(n) = \sum_{k\le\sqrt{n}}\mu(k)\lfloor n/k^2\rfloor \sim \frac{n}{\zeta(2)} = \frac{6n}{\pi^2}$

$Q(10^6) \approx 10^6 \times 0.607927 \approx \mathbf{607927}$.

```json
{"a": 1135, "b": 1998.54, "c": 70, "d": 0.8912, "e": 607927}
```