

```python
def h(a: list[int]) -> int:
    total = 0
    best = 0

    for i, x in enumerate(a):
        if i % 3 == 2:
            x = -x

        total += x
        if total < 0:
            total = 0

        if total > best:
            best = total

    return best
```

```json
{"q1": 9, "q2": 17}
```