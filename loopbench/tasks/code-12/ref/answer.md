<think>Working... {"decoy": 1}</think>
Here is the file:

```python
"""Money helpers working in integer cents."""
from fractions import Fraction

__all__ = ["allocate", "split_even", "format_cents"]


def allocate(amount, weights):
    weights = list(weights)
    if any(w < 0 for w in weights):
        raise ValueError("negative weight")
    ws = [Fraction(w) for w in weights]
    total = sum(ws)
    if not ws or total == 0:
        raise ValueError("weights sum to zero")
    sign = -1 if amount < 0 else 1
    a = abs(amount)
    exact = [a * w / total for w in ws]
    parts = [int(e) for e in exact]
    left = a - sum(parts)
    order = sorted(range(len(ws)), key=lambda i: (-(exact[i] - parts[i]), i))
    for i in order[:left]:
        parts[i] += 1
    return [sign * p for p in parts]


def split_even(amount, n):
    if n <= 0:
        raise ValueError("n must be positive")
    return allocate(amount, [1] * n)


def format_cents(c):
    sign = "-" if c < 0 else ""
    c = abs(c)
    return f"{sign}${c // 100:,}.{c % 100:02d}"
```
