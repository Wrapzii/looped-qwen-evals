<think>Working... {"decoy": 1}</think>
```python
def inv(y):
    x = (y - 0x9E37) & 0xFFFF
    # undo x ^= x<<3 (repeat)
    r = x
    for _ in range(6):
        r = x ^ ((r << 3) & 0xFFFF)
    x = (r * 6493) & 0xFFFF
    r = x
    for _ in range(3):
        r = x ^ (r >> 7)
    return r
```
```json
{"x_0000": 58330, "x_1234": 41378, "x_beef": 4797}
```