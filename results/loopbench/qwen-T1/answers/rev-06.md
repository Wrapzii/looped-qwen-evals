

```python
MASK32 = 0xFFFFFFFF

def g(x: int) -> int:
    x &= MASK32

    # Adjacent bit swap:
    # bit 2i   <- old bit 2i+1
    # bit 2i+1 <- old bit 2i
    swapped = (((x << 1) & 0xAAAAAAAA) | ((x >> 1) & 0x55555555)) & MASK32

    # Rotate left by 7
    y = ((swapped << 7) | (swapped >> 25)) & MASK32

    # The loop in the assembly is a popcount of y.
    pc = bin(y).count("1")

    # Final: y ^ (y >> 13) ^ pc*pc
    return (y ^ (y >> 13) ^ (pc * pc)) & MASK32
```

```json
{"q1": 257, "q2": 30739}
```