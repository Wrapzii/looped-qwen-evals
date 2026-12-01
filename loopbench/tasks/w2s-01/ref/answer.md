<think>Working... {"decoy": 1}</think>
```python
def world_to_screen(pos, view, proj, width, height):
    def M(a):
        return [[a[c * 4 + r] for c in range(4)] for r in range(4)]
    V, P = M(view), M(proj)
    v = [pos[0], pos[1], pos[2], 1.0]
    e = [sum(V[r][k] * v[k] for k in range(4)) for r in range(4)]
    c = [sum(P[r][k] * e[k] for k in range(4)) for r in range(4)]
    if c[3] <= 0:
        return None
    nx, ny, nz = c[0] / c[3], c[1] / c[3], c[2] / c[3]
    if nz < -1 or nz > 1:
        return None
    return (( nx + 1) / 2 * width, (1 - ny) / 2 * height, (nz + 1) / 2)
```