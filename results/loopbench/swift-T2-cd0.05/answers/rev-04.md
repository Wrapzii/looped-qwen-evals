

```python
def inv(y: int) -> int:
    """Inverse of h on 16-bit unsigned integers (0..65535)."""
    y &= 0xFFFF

    # Undo: x = (x + 0x9E37) & 0xFFFF
    d = (y - 0x9E37) & 0xFFFF

    # Undo: x ^= (x << 3) & 0xFFFF
    # Invert (I + S) where S is left-shift by 3:
    # (I + S)^(-1) = I + S + S^2 + S^3 + S^4 + S^5  (mod 2^16)
    c = d
    c ^= (d << 3) & 0xFFFF
    c ^= (d << 6) & 0xFFFF
    c ^= (d << 9) & 0xFFFF
    c ^= (d << 12) & 0xFFFF
    c ^= (d << 15) & 0xFFFF

    # Undo: x = (x * 0x2F5) & 0xFFFF
    # 0x2F5 = 757, and 757 * 0x195D == 1 (mod 2^16)
    b = (c * 0x195D) & 0xFFFF

    # Undo: x ^= x >> 7
    # Invert (I + R) where R is right-shift by 7:
    # (I + R)^(-1) = I + R + R^2  (mod 2^16)
    a = b
    a ^= (b >> 7)
    a ^= (b >> 14)

    return a & 0xFFFF
```

```json
{"x_0000": 58330, "x_1234": 224, "x_beef": 4749}
```