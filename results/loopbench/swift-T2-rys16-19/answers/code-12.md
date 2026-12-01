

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

    frac_weights = [Fraction(w) for w in weights]
    total = sum(frac_weights)

    if total == 0:
        raise ValueError("weights sum to zero")

    negative = amount < 0
    abs_amount = abs(amount)

    exact_shares = [Fraction(abs_amount) * fw / total for fw in frac_weights]

    floors = [int(s) for s in exact_shares]
    remainders = [s - int(s) for s in exact_shares]

    leftover = abs_amount - sum(floors)

    order = sorted(range(len(remainders)), key=lambda i: (-remainders[i], i))

    for i in range(leftover):
        floors[order[i]] += 1

    if negative:
        floors = [-f for f in floors]

    return floors


def split_even(amount, n):
    if n <= 0:
        raise ValueError("n must be positive")
    return allocate(amount, [1] * n)


def format_cents(c):
    negative = c < 0
    abs_c = abs(c)
    dollars = abs_c // 100
    cents = abs_c % 100
    dollar_str = f"{dollars:,}"
    if negative:
        return f"-${dollar_str}.{cents:02d}"
    return f"${dollar_str}.{cents:02d}"
```