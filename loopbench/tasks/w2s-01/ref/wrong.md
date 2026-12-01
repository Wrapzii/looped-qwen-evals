Common mistake: flat arrays read row-major.
```python
def world_to_screen(pos, view, proj, width, height):
    V = [view[r * 4:(r + 1) * 4] for r in range(4)]
    P = [proj[r * 4:(r + 1) * 4] for r in range(4)]
    v = [pos[0], pos[1], pos[2], 1.0]
    e = [sum(V[r][k] * v[k] for k in range(4)) for r in range(4)]
    c = [sum(P[r][k] * e[k] for k in range(4)) for r in range(4)]
    if c[3] <= 0:
        return None
    nx, ny, nz = c[0] / c[3], c[1] / c[3], c[2] / c[3]
    if nz < -1 or nz > 1:
        return None
    return ((nx + 1) / 2 * width, (1 - ny) / 2 * height, (nz + 1) / 2)
```