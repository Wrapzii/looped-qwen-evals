You are writing an ESP overlay for a game. The engine is closed-source. You located the camera's combined view-projection matrix in memory: 16 consecutive 32-bit floats, shown here in ADDRESS order, 4 per line (Cheat-Engine float view):

```text
7FF6A1C04B40:   0.678800702   0.0651160404   0.532917023   0.532850444
7FF6A1C04B50:   0   1.42294824  -0.0852667242  -0.0852560699
7FF6A1C04B60:  -0.429620683   0.102883339   0.842008948   0.841903687
7FF6A1C04B70:  -267.22406  -98.2226562  -53.5919228  -53.0852242
```

You do not know whether it is stored row- or column-major, or whether the engine multiplies row vectors (`v * M`) or column vectors (`M * v`). The game renders at 1920x1080. With the camera frozen you recorded where some world points appear (pixel coordinates, origin top-left, y down):

- world [330.91, 66.82, -57.39] -> pixel (711.13, 442.48)
- world [570.31, 76.44, -18.81] -> pixel (1497.81, 431.86)
- world [259.75, 151.51, 7.18] -> pixel (-190.16, -389.39)
- world [649.82, 180.48, 193.0] -> pixel (1158.33, 269.23)

The engine uses Direct3D clip conventions: after the perspective divide a point is visible in depth when 0 <= z_ndc <= 1; x_ndc in [-1, 1] maps left-to-right to [0, 1920] and y_ndc = +1 is the TOP of the screen.

1. Write `w2s(pos, width=1920, height=1080)` in a ```python block (standard library only) with the matrix values embedded. Return `(sx, sy)` or `None` when clip w <= 0 or z_ndc is outside [0, 1] (do not clip laterally). It is graded on hidden world points (tolerance 0.01 px).
2. Which four dump indices (0-15, address order) hold the coefficients that produce clip-space w?

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"w_indices": [<int>, <int>, <int>, <int>]}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.