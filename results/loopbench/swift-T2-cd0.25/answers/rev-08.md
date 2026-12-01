

```python
def hs(s: bytes) -> int:
    h = 0x811c9dc5
    for b in s:
        h ^= b
        h = (h * 0x1000193) & 0xFFFFFFFF
        h = ((h << 5) | (h >> 27)) & 0xFFFFFFFF
    h ^= (h >> 16)
    return h & 0xFFFFFFFF
```

```json
{"q1": 183116413, "q2": 141170443}
```