<think>Working... {"decoy": 1}</think>
```python
import math


def project(cam, point, width, height):
    yaw, pitch, roll = (math.radians(cam[k]) for k in ("yaw", "pitch", "roll"))
    cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    # rotation R = Rz(yaw) @ Ry(pitch) @ Rx(roll); columns are the camera's forward, left, up axes in world space
    Rz = [[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]
    Ry = [[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]]
    Rx = [[1, 0, 0], [0, cr, -sr], [0, sr, cr]]
    mm = lambda A, B: [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    Rm = mm(mm(Rz, Ry), Rx)
    d = [point[i] - cam["pos"][i] for i in range(3)]
    fwd = sum(Rm[i][0] * d[i] for i in range(3))
    left = sum(Rm[i][1] * d[i] for i in range(3))
    up = sum(Rm[i][2] * d[i] for i in range(3))
    if fwd < cam["near"] or fwd > cam["far"]:
        return None
    t = math.tan(math.radians(cam["fov"]) / 2)
    if cam["fov_axis"] == "horizontal":
        tx, ty = t, t * height / width
    else:
        tx, ty = t * width / height, t
    nx = -left / (fwd * tx)
    ny = up / (fwd * ty)
    return ((nx + 1) / 2 * width, (1 - ny) / 2 * height)
```