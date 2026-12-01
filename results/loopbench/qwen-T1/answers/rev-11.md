

```python
def ds(a: int) -> int:
    # Emulate the 32-bit `int` argument passed in %edi.
    a &= 0xFFFFFFFF
    if a >= 0x80000000:
        a -= 0x100000000

    if a == 0:
        return 0

    neg = a < 0
    n = -a if neg else a

    sign = 1
    total = 0

    while n > 0:
        n, r = divmod(n, 10)
        total += sign * r
        sign = -sign

    if neg:
        total = -total

    # Emulate the 32-bit signed return value.
    total &= 0xFFFFFFFF
    if total >= 0x80000000:
        total -= 0x100000000

    return total
```

```json
{"q1": -18, "q2": 7}
```