<think>Working... {"decoy": 1}</think>
```python
def g(x):
    M = 0xFFFFFFFF
    x = ((x >> 1) & 0x55555555) | ((x & 0x55555555) << 1)
    x &= M
    x = ((x << 7) | (x >> 25)) & M
    c = bin(x).count("1")
    return (x ^ (x >> 13) ^ (c * c)) & M
```
```json
{"q1": 257, "q2": 30739}
```