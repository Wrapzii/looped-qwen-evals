

```python
def cl(x: int, lo: int, hi: int) -> int:
    MASK = (1 << 64) - 1
    SIGN = 1 << 63
    C = 0x9e3779b97f4a7c15

    def to_signed64(v: int) -> int:
        v &= MASK
        return v - (1 << 64) if v >= SIGN else v

    x = to_signed64(x)
    lo = to_signed64(lo)
    hi = to_signed64(hi)

    if lo > hi:
        rsi = lo
        rdx = hi
    else:
        rsi = hi
        rdx = lo

    if rsi > x:
        rsi = x

    if rdx <= x:
        rdx = rsi

    rax = (C * rdx) & MASK
    rdx = rdx & 7
    rax = (rax >> 58) - rdx
    rax &= MASK

    return rax - (1 << 64) if rax >= SIGN else rax
```

```json
{"q1": 2, "q2": -4}
```