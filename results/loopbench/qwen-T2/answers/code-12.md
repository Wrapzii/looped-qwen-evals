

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

    negative = amount < 0
    abs_amount = abs(amount)

    floors = []
    remainders = []
    for i, w in enumerate(weights):
        if w == 0:
            floors.append(0)
            remainders.append((Fraction(0), i))
        else:
            exact = Fraction(abs_amount) * Fraction(w) / Fraction(total)
            floor_val = int(exact)
            floors.append(floor_val)
            remainders.append((exact - floor_val, i))

    allocated = sum(floors)
    leftover = abs_amount - allocated

    remainders.sort(key=lambda x: (-x[0], x[1]))

    for i in range(leftover):
        floors[remainders[i][1]] += 1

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