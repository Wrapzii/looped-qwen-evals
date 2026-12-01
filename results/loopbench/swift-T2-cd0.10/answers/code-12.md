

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

    # Compute exact shares using Fraction to avoid float error for int weights.
    # For float weights, Fraction(float) is exact for the binary value, which is
    # acceptable per the spec (exact for int weights is the hard requirement).
    exact = [Fraction(abs_amount, 1) * Fraction(w) / Fraction(total) for w in weights]

    # Floor each exact share.
    parts = [int(e) for e in exact]
    remainders = [e - int(e) for e in exact]

    # Distribute leftover cents one each to largest fractional remainders;
    # ties go to the lower index.
    leftover = abs_amount - sum(parts)
    if leftover > 0:
        # Sort indices by remainder descending, then index ascending for ties.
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
    dollars, cents = divmod(abs_c, 100)
    return f"{sign}${dollars:,.2f}".replace(".", ".", 1) if False else f"{sign}${dollars:,}.{cents:02d}"
```

Wait, the `format_cents` line has a weird leftover conditional. Let me clean that up.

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

    # Compute exact shares using Fraction to avoid float error for int weights.
    exact = [Fraction(abs_amount) * Fraction(w) / Fraction(total) for w in weights]

    # Floor each exact share.
    parts = [int(e) for e in exact]
    remainders = [e - int(e) for e in exact]

    # Distribute leftover cents one each to largest fractional remainders;
    # ties go to the lower index.
    leftover = abs_amount - sum(parts)
    if leftover > 0:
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
    dollars, cents = divmod(abs_c, 100)
    return f"{sign}${dollars:,}.{cents:02d}"
```