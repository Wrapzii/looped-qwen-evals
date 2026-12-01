

```python
def hs(s: bytes) -> int:
    h = 0x811c9dc5
    for b in s:
        h ^= b
        h = (h * 0x01000193) & 0xFFFFFFFF
    h ^= (h >> 16)
    return h & 0xFFFFFFFF
```

```json
{"q1": 1835174033, "q2": 3399503432}
```