

```python
"""Money helpers working in integer cents."""

from fractions import Fraction

__all__ = ["allocate", "split_even", "format_cents"]


def allocate(amount, weights):
    if not weights:
        raise ValueError("weights must be non-empty")

    for w in weights:
        if w < 0:
            raise ValueError("weights must be non-negative")

    total = sum(weights)
    if total == 0:
        raise ValueError("weights sum to zero")

    sign = -1 if amount < 0 else 1
    abs_amount = abs(amount)

    total_frac = Fraction(total)
    exact = [Fraction(abs_amount * w, total_frac) for w in weights]
    base = [int(e) for e in exact]
    remainders = [e - b for e, b in zip(exact, base)]

    leftover = abs_amount - sum(base)
    order = sorted(range(len(weights)), key=lambda i: (-remainders[i], i))
    for i in order[:leftover]:
        base[i] += 1

    return [sign * b for b in base]


def split_even(amount, n):
    if n <= 0:
        raise ValueError("n must be positive")
    return allocate(amount, [1] * n)


def format_cents(c):
    sign = "-" if c < 0 else ""
    cents = abs(c)
    dollars, remainder = divmod(cents, 100)
    return f"{sign}${dollars:,}.{remainder:02d}"
```