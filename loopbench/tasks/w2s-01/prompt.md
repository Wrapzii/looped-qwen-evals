Implement `world_to_screen(pos, view, proj, width, height)` in pure Python (standard library only, no numpy) for an OpenGL-style renderer with these conventions:

- `pos` is a world-space point `(x, y, z)`; world and eye space are right-handed, the camera looks down its local -Z axis, +Y is up.
- `view` and `proj` are each a flat list of 16 floats in **column-major** order (the layout passed to `glUniformMatrix4fv(..., GL_FALSE, ...)`), for matrices that act on **column vectors**: `clip = proj * view * [x, y, z, 1]^T`.
- Clip space is OpenGL's: after the perspective divide, visible depth is `-1 <= z_ndc <= 1`.
- Screen: pixel coordinates with (0, 0) at the TOP-LEFT corner of the window, x to the right, y DOWN; x_ndc = -1 maps to 0 and +1 maps to `width`; y_ndc = +1 maps to 0 and -1 maps to `height` (no half-pixel offset).

Return `None` if the point is not in front of the camera (clip w <= 0) or its z_ndc is outside [-1, 1] (closer than the near plane or farther than the far plane). Otherwise return the tuple `(sx, sy, depth)` with depth = (z_ndc + 1) / 2 - even if sx/sy fall outside the window (no lateral clipping).

Return the function in a ```python block. It is graded on hidden cameras and points (including points behind the camera, inside the near plane, beyond the far plane and around the window edges) with a tolerance of 1e-6 relative.
