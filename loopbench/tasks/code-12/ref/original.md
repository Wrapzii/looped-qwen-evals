```python
"""Money helpers working in integer cents."""

__all__ = ["allocate", "split_even", "format_cents"]


def allocate(amount, weights):
    total = sum(weights)
    if total == 0:
        raise ValueError("weights sum to zero")
    return [round(amount * w / total) for w in weights]


def split_even(amount, n):
    return allocate(amount, [1] * n)


def format_cents(c):
    return f"${c / 100:.2f}"
```
