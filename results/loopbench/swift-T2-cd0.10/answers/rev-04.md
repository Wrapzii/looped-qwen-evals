

```python
def inv(y: int) -> int:
    """Inverse of h on 16-bit unsigned integers."""
    M = 0xFFFF

    # Invert: x = (d + 0x9E37) & 0xFFFF
    d = (y - 0x9E37) & M

    # Invert: d = c ^ (c << 3) & 0xFFFF
    # Since L(c) = (c << 3) & 0xFFFF is nilpotent (L^6 = 0),
    # the inverse is I + L + L^2 + L^3 + L^4 + L^5.
    c = (d ^ (d << 3) ^ (d << 6) ^ (d << 9) ^ (d << 12) ^ (d << 15)) & M

    # Invert: c = (b * 0x2F5) & 0xFFFF
    # 0x2F5 ^ -1 mod 2^16 is 0x195D.
    b = (c * 0x195D) & M

    # Invert: b = x ^ (x >> 7)
    # For R(x) = x >> 7, R^3 = 0, so the inverse is I + R + R^2.
    x = (b ^ (b >> 7) ^ (b >> 14)) & M

    return x
```

```json
{"x_0000": 58330, "x_1234": 942, "x_beef": 4797}
```