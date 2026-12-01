

```python
"""Money helpers working in integer cents."""

from fractions import Fraction

__all__ = ["allocate", "split_even", "format_cents"]


def allocate(amount, weights):
    if not weights:
        raise ValueError("weights list is empty")

    for w in weights:
        if w < 0:
            raise ValueError("negative weights are not allowed")

    total = sum(weights)
    if total == 0:
        raise ValueError("weights sum to zero")

    sign = -1 if amount < 0 else 1
    abs_amount = abs(amount)

    total_frac = Fraction(total)
    exact_shares = [Fraction(abs_amount) * Fraction(w) / total_frac for w in weights]

    parts = [int(s) for s in exact_shares]
    remainders = [s - int(s) for s in exact_shares]

    leftover = abs_amount - sum(parts)

    order = sorted(range(len(weights)), key=lambda i: (-remainders[i], i))
    for i in order[:leftover]:
        parts[i] += 1

    if sign == -1:
        parts = [-p for p in parts]

    return parts


def split_even(amount, n):
    if n <= 0:
        raise ValueError("n must be positive")
    return allocate(amount, [1] * n)


def format_cents(c):
    sign = "-" if c < 0 else ""
    abs_c = abs(c)
    dollars = abs_c // 100
    cents = abs_c % 100
    return f"{sign}${dollars:,}.{cents:02d}"
```