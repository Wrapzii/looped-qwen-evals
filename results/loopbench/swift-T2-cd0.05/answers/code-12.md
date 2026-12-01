

```python
"""Money helpers working in integer cents."""

from fractions import Fraction

__all__ = ["allocate", "split_even", "format_cents"]


def allocate(amount, weights):
    if not weights:
        raise ValueError("weights list is empty")

    for w in weights:
        if w < 0:
            raise ValueError("weights must be non-negative")

    total = sum(weights)
    if total == 0:
        raise ValueError("weights sum to zero")

    sign = -1 if amount < 0 else 1
    amount_abs = abs(amount)

    # Compute exact fractional shares using Fraction to avoid float error.
    # For zero weights, the share is exactly 0.
    shares = [
        Fraction(amount_abs, 1) * Fraction(w, total) if w != 0 else Fraction(0, 1)
        for w in weights
    ]

    # Floor of each exact share.
    base = [int(s) for s in shares]

    # Fractional remainders (exact).
    remainders = [s - b for s, b in zip(shares, base)]

    # Leftover cents to distribute.
    leftover = amount_abs - sum(base)

    # Sort indices by remainder descending; ties go to lower index.
    # We need to give 1 cent to the `leftover` indices with largest remainders.
    # Use stable sort by (-remainder, index) so ties go to lower index.
    order = sorted(range(len(weights)), key=lambda i: (-remainders[i], i))

    for i in order[:leftover]:
        base[i] += 1

    if sign == -1:
        return [-x for x in base]
    return base


def split_even(amount, n):
    if n <= 0:
        raise ValueError("n must be positive")
    return allocate(amount, [1] * n)


def format_cents(c):
    sign = "-" if c < 0 else ""
    abs_c = abs(c)
    dollars = abs_c // 100
    cents = abs_c % 100
    # Format dollars with thousands separators
    dollars_str = f"{dollars:,}"
    return f"{sign}${dollars_str}.{cents:02d}"
```