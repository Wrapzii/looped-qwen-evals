<think>Working... {"decoy": 1}</think>
```python
"""Projection helpers for the debug overlay.

Conventions: matrices are 4x4 nested lists of ROWS that act on COLUMN vectors (v' = M @ v).
OpenGL clip space (visible depth -1 <= z_ndc <= 1). Screen pixels: origin at the top-left corner of the window,
x right, y down; the window spans [0, width] x [0, height] (pixel i covers [i, i+1)).
"""
import math

__all__ = ["mat_mul", "mat_vec", "compose", "world_to_screen", "on_screen", "screen_distance"]


def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def mat_vec(m, v):
    return [sum(m[i][j] * v[j] for j in range(4)) for i in range(4)]


def compose(proj, view):
    """Combined matrix that applies `view` first, then `proj`."""
    return mat_mul(proj, view)


def world_to_screen(pos, view_proj, width, height):
    """(sx, sy, depth01) or None if not visible in depth (behind camera / before near / beyond far)."""
    clip = mat_vec(view_proj, [pos[0], pos[1], pos[2], 1.0])
    if clip[3] <= 0:
        return None
    nx = clip[0] / clip[3]
    ny = clip[1] / clip[3]
    nz = clip[2] / clip[3]
    if nz < -1 or nz > 1:
        return None
    sx = (nx + 1) * 0.5 * width
    sy = (1 - ny) * 0.5 * height
    return (sx, sy, (nz + 1) * 0.5)


def on_screen(pt, width, height, margin=0):
    """True if a projected point lies inside the window shrunk by `margin` pixels on every side."""
    if pt is None:
        return False
    x, y = pt[0], pt[1]
    return margin <= x < width - margin and margin <= y < height - margin


def screen_distance(a, b, view_proj, width, height):
    """Pixel distance between the projections of two world points, or None if either is not visible."""
    pa = world_to_screen(a, view_proj, width, height)
    pb = world_to_screen(b, view_proj, width, height)
    if pa is None or pb is None:
        return None
    return math.hypot(pa[0] - pb[0], pa[1] - pb[1])
```
