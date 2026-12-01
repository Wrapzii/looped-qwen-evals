<think>Working... {"decoy": 1}</think>
```python
def ds(a):
    u = (-a) & 0xFFFFFFFF if a < 0 else a
    s, k = 0, 1
    while u:
        s += (u % 10) * k
        k = -k
        u //= 10
    return -s if a < 0 else s
```
```json
{"q1": -18, "q2": 7}
```