Write `project(cam, point, width, height)` for a Source-engine-like game (pure Python, standard library only).

World axes: Z is up; a camera with all angles 0 looks along +X, with +Y to its LEFT and +Z up (right-handed). Angles are in degrees:
- `yaw` rotates about world +Z; positive yaw turns LEFT (counter-clockwise seen from above), so yaw = 90 looks along +Y.
- `pitch` is positive when looking DOWN (pitch = 90 looks straight down -Z).
- `roll` is about the view direction; positive roll rotates the camera's LEFT side UP (the image rotates clockwise on screen).
- The camera orientation is obtained by applying roll first, then pitch, then yaw, each as a rotation of the camera's body (equivalently R = Rz(yaw) * Ry(pitch) * Rx(roll), with the standard right-handed rotation matrices and pitch sign as defined above).

`cam` is a dict: `pos` [x, y, z], `yaw`, `pitch`, `roll`, `fov` (full angle in degrees), `fov_axis` ("horizontal" or "vertical": which screen axis `fov` spans; the other follows from the aspect ratio width/height with square pixels), `near`, `far`. A point is visible in depth when its distance ALONG the view direction d satisfies near <= d <= far; otherwise return None. Otherwise return `(sx, sy)` pixel coordinates: origin at the top-left corner, y down; the left edge of the field of view maps to 0 and the right edge to `width`, the top edge to 0 and the bottom to `height` (no lateral clipping).

Return the function in a ```python block. Graded on hidden cameras and points (tolerance 1e-6 relative).


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.