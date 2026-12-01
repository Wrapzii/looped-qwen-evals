

```python
"""Money helpers working in integer cents."""

from fractions import Fraction

__all__ = ["allocate", "split_even", "format_cents"]


def allocate(amount, weights):
    if not weights:
        raise ValueError("weights list is empty")
    for w in weights:
        if w < 0:
            raise ValueError("negative weights not allowed")

    # Convert weights to Fractions for exact arithmetic
    w_fracs = [Fraction(w) for w in weights]
    total = sum(w_fracs)

    if total == 0:
        raise ValueError("weights sum to zero")

    neg = amount < 0
    abs_amount = abs(amount)

    # Compute exact shares, floors, and fractional remainders
    floors = []
    remainders = []
    for wf in w_fracs:
        exact = Fraction(abs_amount) * wf / total
        fl = exact.numerator // exact.denominator
        rem = exact - fl
        floors.append(fl)
        remainders.append(rem)

    # Distribute leftover cents via largest-remainder method
    leftover = abs_amount - sum(floors)

    # Sort by largest remainder first; ties broken by lower index
    indices = sorted(range(len(weights)), key=lambda i: (-remainders[i], i))

    for i in range(leftover):
        floors[indices[i]] += 1

    if neg:
        floors = [-f for f in floors]

    return floors


def split_even(amount, n):
    if n <= 0:
        raise ValueError("n must be positive")
    return allocate(amount, [1] * n)


def format_cents(c):
    neg = c < 0
    abs_c = abs(c)
    dollars = abs_c // 100
    cents = abs_c % 100
    dollar_str = f"{dollars:,}"
    sign = "-" if neg else ""
    return f"{sign}${dollar_str}.{cents:02d}"
```