

```python
def cl(x: int, lo: int, hi: int) -> int:
    MASK = (1 << 64) - 1
    G = 0x9e3779b97f4a7c15

    def to_s64(v: int) -> int:
        v &= MASK
        return v - (1 << 64) if v >= (1 << 63) else v

    x = to_s64(x)
    lo = to_s64(lo)
    hi = to_s64(hi)

    if lo > hi:
        rsi, rdx = lo, hi
    else:
        rsi, rdx = hi, lo

    if x > rsi:
        rsi = x
    if x <= rdx:
        rdx = rsi

    rax = (G * rdx) & MASK
    rdx &= 7  # `and $0x7,%edx` zero-extends to 64 bits
    rax >>= 58
    rax = (rax - rdx) & MASK

    return to_s64(rax)
```

```json
{"q1": 61, "q2": 47}
```