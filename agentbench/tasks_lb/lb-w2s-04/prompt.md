Implement mouse picking: `screen_to_world_ray(sx, sy, view, proj, width, height)` in pure Python (standard library only, no numpy).

- `view` and `proj` are 4x4 matrices given as nested lists of ROWS, acting on COLUMN vectors (`clip = proj @ view @ [x, y, z, 1]`). OpenGL conventions: right-handed, camera looks down -Z, NDC depth -1 (near plane) .. +1 (far plane). `proj` is a general perspective matrix (do not assume a particular field of view).
- `(sx, sy)` are pixel coordinates as floats: (0, 0) is the top-left corner of the window, y grows downward, (width, height) is the bottom-right corner.

Return `(origin, direction)`: `origin` is the camera's world-space position as a list of 3 floats, `direction` the UNIT vector (list of 3 floats) from the camera through that screen position, pointing into the scene.

Return the code in a ```python block. Graded on hidden cameras/pixels (tolerance 1e-6).


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.