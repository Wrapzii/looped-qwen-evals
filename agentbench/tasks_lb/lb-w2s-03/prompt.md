You maintain the Python module `w2s.py` shown below.

## Bug report

The overlay draws boxes in the wrong places. Symptoms reported by testers:

- Boxes drift towards one corner and move the wrong way when the camera turns; `mat_vec` of a matrix whose first row
  is `[1, 2, 3, 4]` times `[1, 1, 1, 1]` gives the wrong first component.
- `compose(proj, view)` must apply `view` first and then `proj` (column-vector convention).
- Objects behind the player get drawn mirrored on screen; objects closer than the near plane or beyond the far plane
  are drawn too. They must yield None.
- Vertical positions are wildly off and objects higher up in the world appear LOWER on screen.
- Everything is shifted half a pixel to the right compared to the reference renderer (which maps x_ndc=-1 to exactly 0).
- The returned depth must be in [0, 1] (`(z_ndc + 1) / 2`).
- `on_screen` reports points at x == width or y == height as visible; the window covers [0, width) x [0, height),
  shrunk by `margin` on every side.

Fix the module so it follows the conventions in its docstring.

## Current `w2s.py`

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
    return [sum(m[j][i] * v[j] for j in range(4)) for i in range(4)]


def compose(proj, view):
    """Combined matrix that applies `view` first, then `proj`."""
    return mat_mul(view, proj)


def world_to_screen(pos, view_proj, width, height):
    """(sx, sy, depth01) or None if not visible in depth (behind camera / before near / beyond far)."""
    clip = mat_vec(view_proj, [pos[0], pos[1], pos[2], 1.0])
    if clip[2] < 0:
        return None
    nx = clip[0] / clip[3]
    ny = clip[1]
    nz = clip[2] / clip[3]
    sx = (nx + 1) * 0.5 * width + 0.5
    sy = (ny + 1) * 0.5 * height
    return (sx, sy, nz)


def on_screen(pt, width, height, margin=0):
    """True if a projected point lies inside the window shrunk by `margin` pixels on every side."""
    if pt is None:
        return False
    x, y = pt[0], pt[1]
    return margin <= x <= width - margin and margin <= y <= height - margin


def screen_distance(a, b, view_proj, width, height):
    """Pixel distance between the projections of two world points, or None if either is not visible."""
    pa = world_to_screen(a, view_proj, width, height)
    pb = world_to_screen(b, view_proj, width, height)
    if pa is None or pb is None:
        return None
    return math.hypot(pa[0] - pb[0], pa[1] - pb[1])
```

## What to return

Return the COMPLETE fixed `w2s.py` in a single ```python fenced block (a unified diff in a ```diff block is also accepted). Standard library only. Hidden tests will `import w2s`.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.