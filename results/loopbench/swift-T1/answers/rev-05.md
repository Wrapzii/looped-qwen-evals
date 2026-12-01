

```python
def f(x: int) -> int:
    MASK = 0xFFFFFFFF
    x &= MASK

    if x <= 1:
        return 0

    CONST = 0xAAAAAAAB
    THRESH = 0x55555555

    i = 0
    acc = 0

    while True:
        # 32-bit multiplication by the inverse of 3 modulo 2^32.
        # This branch is taken exactly when x is divisible by 3.
        if ((x * CONST) & MASK) <= THRESH:
            x = ((x * CONST) >> 33) & MASK
        elif x & 1:
            x = (5 * x + 1) & MASK
        else:
            x >>= 1

        acc = (acc + (i ^ x)) & MASK
        i += 1

        if i > 39 or x <= 1:
            break

    return acc
```

```json
{"q1": 61, "q2": 330}
```