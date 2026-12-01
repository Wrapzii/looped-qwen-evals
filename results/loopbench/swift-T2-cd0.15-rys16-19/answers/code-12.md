

```python
"""Money helpers working in integer cents."""

from fractions import Fraction

__all__ = ["allocate", "split_even", "format_cents"]


def allocate(amount, weights):
    if not weights:
        raise ValueError("weights list is empty")
    for w in weights:
        if w < 0:
            raise ValueError("negative weight")
    total = sum(weights)
    if total == 0:
        raise ValueError("weights sum to zero")

    negative = amount < 0
    amount_abs = abs(amount)

    # Compute exact shares using Fraction (no float error for int weights)
    exact_shares = [Fraction(amount_abs, total) * w for w in weights]

    # Floor of each share
    floors = [int(s) for s in exact_shares]

    # Fractional remainders (exact)
    remainders = [s - f for s, f in zip(exact_shares, floors)]

    # Leftover cents to distribute
    leftover = amount_abs - sum(floors)

    # Distribute leftover: largest remainder first, ties to lower index
    indices = sorted(range(len(weights)), key=lambda i: (-remainders[i], i))

    for i in range(leftover):
        floors[indices[i]] += 1

    if negative:
        floors = [-f for f in floors]

    return floors


def split_even(amount, n):
    if n <= 0:
        raise ValueError("n must be positive")
    return allocate(amount, [1] * n)


def format_cents(c):
    negative = c < 0
    c_abs = abs(c)
    dollars = c_abs // 100
    cents = c_abs % 100
    dollar_str = f"{dollars:,}"
    result = f"${dollar_str}.{cents:02d}"
    if negative:
        result = "-" + result
    return result
```