

```python
def g(x: int) -> int:
    x &= 0xFFFFFFFF

    # Swap adjacent bits, matching:
    # ecx = ((x << 1) & 0xAAAAAAAA) | ((x >> 1) & 0x55555555)
    y = ((x << 1) & 0xAAAAAAAA) | ((x >> 1) & 0x55555555)
    y &= 0xFFFFFFFF

    # 32-bit rotate left by 7
    z = ((y << 7) | (y >> 25)) & 0xFFFFFFFF

    # Popcount of y, then square it
    p = bin(y).count("1")
    p2 = p * p

    # Final mixing
    return (z ^ (z >> 13) ^ p2) & 0xFFFFFFFF
```

```json
{"q1": 257, "q2": 30739}
```