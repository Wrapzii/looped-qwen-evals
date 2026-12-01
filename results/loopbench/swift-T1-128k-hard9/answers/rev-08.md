

```python
def hs(s: bytes) -> int:
    h = 0x811c9dc5
    for b in s:
        if b == 0:
            break
        h = ((h ^ b) * 0x01000193) & 0xFFFFFFFF
        h = ((h << 5) | (h >> 27)) & 0xFFFFFFFF
    return (h ^ (h >> 16)) & 0xFFFFFFFF
```

```json
{"q1": 1398376453, "q2": 847625763}
```