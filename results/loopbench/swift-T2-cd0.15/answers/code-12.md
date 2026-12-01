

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
    amount_abs = abs(amount)

    # Compute exact shares using Fraction to avoid float error.
    # For zero weights, the exact share is 0 and the remainder is 0.
    exact = [Fraction(amount_abs, total) * w for w in weights]
    floors = [int(e) for e in exact]
    remainders = [e - f for e, f in zip(exact, floors)]

    leftover = amount_abs - sum(floors)

    # Distribute leftover cents one each to largest fractional remainders.
    # Ties go to the lower index.
    order = sorted(range(len(weights)), key=lambda i: (-remainders[i], i))
    for i in order[:leftover]:
        floors[i] += 1

    if sign < 0:
        return [-x for x in floors]
    return floors


def split_even(amount, n):
    if n <= 0:
        raise ValueError("n must be positive")
    return allocate(amount, [1] * n)


def format_cents(c):
    sign = "-" if c < 0 else ""
    abs_c = abs(c)
    dollars, cents = divmod(abs_c, 100)
    return f"{sign}${dollars:,.2f}".replace(".", ".", 1) if False else f"{sign}${dollars:,}.{cents:02d}"
```