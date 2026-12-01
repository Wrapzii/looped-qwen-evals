<think>Working... {"decoy": 1}</think>
```python
MEM = [0.678800702, 0.0651160404, 0.532917023, 0.532850444, 0.0, 1.42294824, -0.0852667242, -0.0852560699, -0.429620683, 0.102883339, 0.842008948, 0.841903687, -267.22406, -98.2226562, -53.5919228, -53.0852242]


def w2s(pos, width=1920, height=1080):
    x, y, z = pos
    c = [x * MEM[0 + j] + y * MEM[4 + j] + z * MEM[8 + j] + MEM[12 + j] for j in range(4)]
    if c[3] <= 0:
        return None
    nx, ny, nz = c[0] / c[3], c[1] / c[3], c[2] / c[3]
    if nz < 0 or nz > 1:
        return None
    return ((nx + 1) / 2 * width, (1 - ny) / 2 * height)
```
```json
{"w_indices": [3, 7, 11, 15]}
```