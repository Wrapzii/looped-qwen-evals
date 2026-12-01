<think>Working... {"decoy": 1}</think>
```python
def _inv(m):
    n = 4
    a = [list(map(float, m[i])) + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(a[r][c]))
        a[c], a[p] = a[p], a[c]
        pv = a[c][c]
        a[c] = [x / pv for x in a[c]]
        for r in range(n):
            if r != c:
                f = a[r][c]
                a[r] = [x - f * y for x, y in zip(a[r], a[c])]
    return [row[n:] for row in a]


def _mv(m, v):
    return [sum(m[i][k] * v[k] for k in range(4)) for i in range(4)]


def screen_to_world_ray(sx, sy, view, proj, width, height):
    vp = [[sum(proj[i][k] * view[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
    inv = _inv(vp)
    nx = 2 * sx / width - 1
    ny = 1 - 2 * sy / height
    a = _mv(inv, [nx, ny, -1, 1]); b = _mv(inv, [nx, ny, 1, 1])
    a = [x / a[3] for x in a[:3]]; b = [x / b[3] for x in b[:3]]
    d = [y - x for x, y in zip(a, b)]
    l = sum(x * x for x in d) ** 0.5
    iv = _inv(view)
    origin = [iv[i][3] / iv[3][3] for i in range(3)]
    return (origin, [x / l for x in d])
```