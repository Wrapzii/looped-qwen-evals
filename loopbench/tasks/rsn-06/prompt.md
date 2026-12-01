Trace this code by hand (do not guess; the details matter).

```python
def weird(a):
    a = list(a)
    i = swaps = 0
    while i < len(a) - 1:
        if a[i] > a[i + 1]:
            a[i], a[i + 1] = a[i + 1], a[i]
            swaps += 1
            i = max(i - 2, 0)
        else:
            i += 2 if a[i] % 2 else 1
    return a, swaps


def chain(n):
    parent = list(range(n))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for i in range(2, n):
        if i % 3 == 0:
            parent[find(i)] = find(i // 3)
        elif i % 2 == 0:
            parent[find(i - 2)] = find(i)
    roots = {find(i) for i in range(n)}
    return len(roots), find(n - 1), parent[:6]
```

1. `weird([5, 1, 4, 2, 8, 3])` returns (list, swaps) = ?
2. `weird([3, 3, 1, 2, 7, 0, 6])` = ?
3. `chain(12)` returns (number of roots, find(11), parent[:6]) = ?  (parent[:6] is the list state at the end)

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"q1_list": [...], "q1_swaps": <int>, "q2_list": [...], "q2_swaps": <int>, "q3_roots": <int>, "q3_find_last": <int>, "q3_parent_prefix": [...]}
```
