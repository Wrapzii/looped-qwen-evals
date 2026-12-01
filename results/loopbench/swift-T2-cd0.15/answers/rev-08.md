

```python
def hs(s: bytes) -> int:
    FNV32_OFFSET = 0x811c9dc5
    FNV32_PRIME = 0x01000193
    MASK = 0xFFFFFFFF

    if not s:
        return 0x811c1cd9

    h = FNV32_OFFSET
    for b in s:
        h ^= b
        h = (h * FNV32_PRIME) & MASK

    return (h ^ (h >> 16)) & MASK
```

```json
{"q1": 1897887263, "q2": 3397308966}
```