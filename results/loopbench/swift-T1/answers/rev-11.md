

The disassembly computes an alternating decimal-digit sum of the magnitude of `a`, starting with the units digit as positive, but it stops before processing the most significant digit. If the original `a` is negative, the accumulated result is negated.

```python
def ds(a: int) -> int:
    # Emulate the 32-bit signed `int` parameter from the x86-64 ABI.
    a &= 0xFFFFFFFF
    if a >= 0x80000000:
        a -= 0x100000000

    if a == 0:
        return 0

    x = -a if a < 0 else a
    total = 0
    sign = 1

    # The assembly loops while the current value is > 9,
    # so the most significant digit is intentionally not added.
    while x > 9:
        x, r = divmod(x, 10)
        total += sign * r
        sign = -sign

    if a < 0:
        total = -total

    # Keep the return value in signed 32-bit range, matching the ABI return.
    total &= 0xFFFFFFFF
    if total >= 0x80000000:
        total -= 0x100000000

    return total
```

```json
{"q1": -9, "q2": 3}
```