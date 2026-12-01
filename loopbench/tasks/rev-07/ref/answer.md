<think>Working... {"decoy": 1}</think>
```python
def h(a):
    best = cur = 0
    for i, x in enumerate(a):
        v = -x if i % 3 == 2 else x
        cur += v
        if cur < 0: cur = 0
        if cur > best: best = cur
    return best
```
```json
{"q1": 5, "q2": 17}
```