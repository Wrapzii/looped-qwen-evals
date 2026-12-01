You maintain the Python module `money.py` shown below.

## Change request

`allocate` and `split_even` lose or invent cents. Make them exact:

- `allocate(amount, weights)` splits an integer number of cents proportionally to non-negative weights (ints or floats)
  so the parts sum EXACTLY to `amount`. Use the largest-remainder method: every part gets the floor of its exact share
  (computed exactly, no float error for int weights - use fractions), then leftover cents go one each to the parts
  with the largest fractional remainders; ties go to the lower index.
- Negative amounts: allocate the absolute value, then negate every part (so `allocate(-5, [1,1])` is `[-3, -2]`).
- Zero weights get 0. If all weights are zero (or the list is empty) raise ValueError; negative weights raise ValueError.
- `split_even(amount, n)` is `allocate(amount, [1]*n)`; `n <= 0` raises ValueError.
- `format_cents(c)` formats with thousands separators and sign: `-123456` -> `"-$1,234.56"`, `5` -> `"$0.05"`.

## Current `money.py`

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

## What to return

Return the COMPLETE updated `money.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import money`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.