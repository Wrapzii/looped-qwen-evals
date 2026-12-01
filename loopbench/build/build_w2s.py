"""World-to-screen task group (w2s-01..05): conventions, reversing a dumped matrix, bug fixing, unprojection,
building matrices from camera angles. Graded numerically on hidden points with tolerance."""
import json, math, random, struct
from bcommon import write_task, json_footer, TASKS

R = random.Random(2026)


def fence(lang, s):
    return f"```{lang}\n{s.rstrip()}\n```"


# ---------------------------------------------------------------- math helpers (builder side)
def sub(a, b): return [x - y for x, y in zip(a, b)]
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def norm(a):
    l = math.sqrt(dot(a, a)); return [x / l for x in a]
def mm(A, B): return [[sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
def mv(A, v): return [sum(A[i][k] * v[k] for k in range(4)) for i in range(4)]
def T(A): return [list(r) for r in zip(*A)]


def gl_lookat(eye, tgt, up):
    f = norm(sub(tgt, eye)); s = norm(cross(f, up)); u = cross(s, f)
    return [s + [-dot(s, eye)], u + [-dot(u, eye)], [-x for x in f] + [dot(f, eye)], [0, 0, 0, 1]]


def gl_persp(fovy, aspect, n, f):
    t = math.tan(fovy / 2)
    return [[1 / (aspect * t), 0, 0, 0], [0, 1 / t, 0, 0], [0, 0, (f + n) / (n - f), 2 * f * n / (n - f)], [0, 0, -1, 0]]


def rand_cam():
    eye = [R.uniform(-50, 50), R.uniform(-10, 30), R.uniform(-50, 50)]
    tgt = [eye[0] + R.uniform(-20, 20), eye[1] + R.uniform(-8, 8), eye[2] + R.uniform(-20, 20)]
    fovy = math.radians(R.uniform(45, 90))
    W, H = R.choice([(1920, 1080), (1280, 720), (800, 600), (2560, 1440)])
    n, f = R.choice([(0.1, 1000.0), (1.0, 200.0), (0.5, 80.0)])
    return eye, tgt, fovy, W, H, n, f


def cam_points(V, eye, fwd, right, up, n, f, fovy, aspect, k=8):
    """Mix of points: inside frustum, near edges, behind camera, inside near plane, beyond far."""
    pts = []
    t = math.tan(fovy / 2)
    for i in range(k):
        kind = i % 8
        if kind in (0, 1, 2):
            d = R.uniform(n * 2, min(f * 0.9, 150))
            x = R.uniform(-0.9, 0.9) * d * t * aspect; y = R.uniform(-0.9, 0.9) * d * t
        elif kind == 3:  # near lateral edge, just inside / outside (still projected)
            d = R.uniform(n * 2, min(f * 0.5, 60))
            x = R.choice([-1, 1]) * R.uniform(0.97, 1.03) * d * t * aspect; y = R.uniform(-1.02, 1.02) * d * t
        elif kind == 4:  # behind
            d = -R.uniform(0.5, 40); x = R.uniform(-5, 5); y = R.uniform(-5, 5)
        elif kind == 5:  # between eye and near plane
            d = R.uniform(0.05, 0.9) * n; x = R.uniform(-0.3, 0.3) * d; y = R.uniform(-0.3, 0.3) * d
        elif kind == 6:  # beyond far
            d = f * R.uniform(1.05, 1.5); x = R.uniform(-0.5, 0.5) * d * t; y = 0.0
        else:
            d = R.uniform(n * 3, min(f * 0.8, 400)); x = R.uniform(-0.5, 0.5) * d * t; y = R.uniform(-0.99, 0.99) * d * t
        p = [eye[j] + fwd[j] * d + right[j] * x + up[j] * y for j in range(3)]
        pts.append([round(c, 4) for c in p])
    return pts


# ---------------------------------------------------------------- w2s-01 implement with explicit GL conventions
W1_REF = '''def world_to_screen(pos, view, proj, width, height):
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
'''
W1_WRONG = '''Common mistake: flat arrays read row-major.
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
```'''


def flat_colmajor(M):
    return [M[r][c] for c in range(4) for r in range(4)]


def w2s01():
    cases = []
    for _ in range(6):
        eye, tgt, fovy, W, H, n, f = rand_cam()
        V = gl_lookat(eye, tgt, [0, 1, 0]); P = gl_persp(fovy, W / H, n, f)
        fwd = norm(sub(tgt, eye)); right = norm(cross(fwd, [0, 1, 0])); up = cross(right, fwd)
        for p in cam_points(V, eye, fwd, right, up, n, f, fovy, W / H, 8):
            cases.append([p, [round(x, 9) for x in flat_colmajor(V)], [round(x, 9) for x in flat_colmajor(P)], W, H])
    ns = {}
    exec(W1_REF, ns)
    exp = [ns["world_to_screen"](*c) for c in cases]
    exp = [list(e) if e else None for e in exp]
    nnone = sum(e is None for e in exp)
    prompt = ("Implement `world_to_screen(pos, view, proj, width, height)` in pure Python (standard library only, no numpy) "
              "for an OpenGL-style renderer with these conventions:\n\n"
              "- `pos` is a world-space point `(x, y, z)`; world and eye space are right-handed, the camera looks down its "
              "local -Z axis, +Y is up.\n"
              "- `view` and `proj` are each a flat list of 16 floats in **column-major** order (the layout passed to "
              "`glUniformMatrix4fv(..., GL_FALSE, ...)`), for matrices that act on **column vectors**: "
              "`clip = proj * view * [x, y, z, 1]^T`.\n"
              "- Clip space is OpenGL's: after the perspective divide, visible depth is `-1 <= z_ndc <= 1`.\n"
              "- Screen: pixel coordinates with (0, 0) at the TOP-LEFT corner of the window, x to the right, y DOWN; "
              "x_ndc = -1 maps to 0 and +1 maps to `width`; y_ndc = +1 maps to 0 and -1 maps to `height` "
              "(no half-pixel offset).\n\n"
              "Return `None` if the point is not in front of the camera (clip w <= 0) or its z_ndc is outside [-1, 1] "
              "(closer than the near plane or farther than the far plane). Otherwise return the tuple "
              "`(sx, sy, depth)` with depth = (z_ndc + 1) / 2 - even if sx/sy fall outside the window (no lateral clipping).\n\n"
              "Return the function in a ```python block. It is graded on hidden cameras and points (including "
              "points behind the camera, inside the near plane, beyond the far plane and around the window edges) "
              "with a tolerance of 1e-6 relative.")
    spec = {"type": "func", "func": "world_to_screen", "cases": cases, "expected": exp, "tol": 1e-6, "none_weight": 0.25}
    write_task("w2s-01", "w2s", "world_to_screen with explicit GL/column-major conventions", prompt, spec,
               fence("python", W1_REF), wrong_answer=W1_WRONG, difficulty="medium")
    return nnone, len(exp)


# ---------------------------------------------------------------- w2s-02 reverse a dumped D3D matrix
def f32(x):
    return struct.unpack("<f", struct.pack("<f", x))[0]


def w2s02():
    W, H = 1920, 1080
    eye = [312.5, 64.0, -128.25]
    tgt = [400.0, 50.0, 10.0]
    n, f = 0.5, 4000.0
    fovy = math.radians(70)
    z = norm(sub(tgt, eye)); x = norm(cross([0, 1, 0], z)); y = cross(z, x)
    Vr = [[x[0], y[0], z[0], 0], [x[1], y[1], z[1], 0], [x[2], y[2], z[2], 0], [-dot(x, eye), -dot(y, eye), -dot(z, eye), 1]]
    ys = 1 / math.tan(fovy / 2); xs = ys / (W / H)
    Pr = [[xs, 0, 0, 0], [0, ys, 0, 0], [0, 0, f / (f - n), 1], [0, 0, -n * f / (f - n), 0]]
    M = mm(Vr, Pr)  # row-vector: clip = [x y z 1] * M
    flat = [f32(M[r][c]) for r in range(4) for c in range(4)]
    shown = [float(f"{v:.9g}") for v in flat]
    Mm = [shown[r * 4:(r + 1) * 4] for r in range(4)]
    ref_src = "MEM = " + repr(shown) + '''


def w2s(pos, width=1920, height=1080):
    x, y, z = pos
    c = [x * MEM[0 + j] + y * MEM[4 + j] + z * MEM[8 + j] + MEM[12 + j] for j in range(4)]
    if c[3] <= 0:
        return None
    nx, ny, nz = c[0] / c[3], c[1] / c[3], c[2] / c[3]
    if nz < 0 or nz > 1:
        return None
    return ((nx + 1) / 2 * width, (1 - ny) / 2 * height)
'''
    ns = {}
    exec(ref_src, ns)
    fwd = z; right = x; up = y
    pts = cam_points(None, eye, fwd, right, up, n, 600.0, fovy, W / H, 40)
    exp = [ns["w2s"](p) for p in pts]
    exp = [list(e) if e else None for e in exp]
    # known pairs (all visible)
    known = []
    for _ in range(40):
        d = R.uniform(5, 300)
        t = math.tan(fovy / 2)
        p = [round(eye[j] + fwd[j] * d + right[j] * R.uniform(-0.8, 0.8) * d * t * W / H + up[j] * R.uniform(-0.8, 0.8) * d * t, 2) for j in range(3)]
        s = ns["w2s"](p)
        if s:
            known.append((p, [round(s[0], 2), round(s[1], 2)]))
        if len(known) == 4:
            break
    dump = []
    base = 0x7FF6A1C04B40
    for r in range(4):
        dump.append(f"{base + 16 * r:012X}:  " + "  ".join(f"{v: .9g}" for v in shown[4 * r:4 * r + 4]))
    pairs = "\n".join(f"- world {p} -> pixel ({s[0]}, {s[1]})" for p, s in known)
    prompt = ("You are writing an ESP overlay for a game. The engine is closed-source. You located the camera's combined "
              "view-projection matrix in memory: 16 consecutive 32-bit floats, shown here in ADDRESS order, 4 per line "
              "(Cheat-Engine float view):\n\n" + fence("text", "\n".join(dump)) +
              "\n\nYou do not know whether it is stored row- or column-major, or whether the engine multiplies row vectors "
              "(`v * M`) or column vectors (`M * v`). The game renders at 1920x1080. With the camera frozen you recorded "
              "where some world points appear (pixel coordinates, origin top-left, y down):\n\n" + pairs +
              "\n\nThe engine uses Direct3D clip conventions: after the perspective divide a point is visible in depth when "
              "0 <= z_ndc <= 1; x_ndc in [-1, 1] maps left-to-right to [0, 1920] and y_ndc = +1 is the TOP of the screen.\n\n"
              "1. Write `w2s(pos, width=1920, height=1080)` in a ```python block (standard library only) with the matrix "
              "values embedded. Return `(sx, sy)` or `None` when clip w <= 0 or z_ndc is outside [0, 1] (do not clip "
              "laterally). It is graded on hidden world points (tolerance 0.01 px).\n"
              "2. Which four dump indices (0-15, address order) hold the coefficients that produce clip-space w?"
              + json_footer('{"w_indices": [<int>, <int>, <int>, <int>]}'))
    spec = {"type": "func", "func": "w2s", "cases": [[p] for p in pts], "expected": exp, "tol": 1e-5, "weight": 0.85, "none_weight": 0.25,
            "parts": [{"key": "w_indices", "expected": [3, 7, 11, 15], "how": "intlist"}]}
    wrong = fence("python", ref_src.replace("x * MEM[0 + j] + y * MEM[4 + j] + z * MEM[8 + j] + MEM[12 + j]",
                                             "x * MEM[4 * j] + y * MEM[4 * j + 1] + z * MEM[4 * j + 2] + MEM[4 * j + 3]")) + \
        '\n```json\n{"w_indices": [12, 13, 14, 15]}\n```'
    write_task("w2s-02", "w2s", "reverse a dumped D3D view-projection matrix from known pairs", prompt, spec,
               fence("python", ref_src) + '\n```json\n{"w_indices": [3, 7, 11, 15]}\n```', wrong_answer=wrong,
               difficulty="hard")
    return sum(e is None for e in exp), len(exp)


# ---------------------------------------------------------------- w2s-03 fix a buggy w2s module (code task)
W3_ORIG = r'''"""Projection helpers for the debug overlay.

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
'''

W3_REF = W3_ORIG.replace('''def mat_vec(m, v):
    return [sum(m[j][i] * v[j] for j in range(4)) for i in range(4)]''', '''def mat_vec(m, v):
    return [sum(m[i][j] * v[j] for j in range(4)) for i in range(4)]''').replace('''    return mat_mul(view, proj)''', '''    return mat_mul(proj, view)''').replace('''    if clip[2] < 0:
        return None
    nx = clip[0] / clip[3]
    ny = clip[1]
    nz = clip[2] / clip[3]
    sx = (nx + 1) * 0.5 * width + 0.5
    sy = (ny + 1) * 0.5 * height
    return (sx, sy, nz)''', '''    if clip[3] <= 0:
        return None
    nx = clip[0] / clip[3]
    ny = clip[1] / clip[3]
    nz = clip[2] / clip[3]
    if nz < -1 or nz > 1:
        return None
    sx = (nx + 1) * 0.5 * width
    sy = (1 - ny) * 0.5 * height
    return (sx, sy, (nz + 1) * 0.5)''').replace('''    return margin <= x <= width - margin and margin <= y <= height - margin''', '''    return margin <= x < width - margin and margin <= y < height - margin''')


def w2s03():
    # tests: generate fixed cameras + expected with the reference implementation (our own code, host-side)
    ns = {}
    exec(W3_REF, ns)
    cams = []
    for _ in range(3):
        eye, tgt, fovy, W, H, n, f = rand_cam()
        V = gl_lookat(eye, tgt, [0, 1, 0]); P = gl_persp(fovy, W / H, n, f)
        fwd = norm(sub(tgt, eye)); right = norm(cross(fwd, [0, 1, 0])); up = cross(right, fwd)
        pts = cam_points(V, eye, fwd, right, up, n, f, fovy, W / H, 16)
        VP = mm(P, V)
        exp = [ns["world_to_screen"](p, VP, W, H) for p in pts]
        cams.append({"V": V, "P": P, "W": W, "H": H, "pts": pts, "exp": [list(e) if e else None for e in exp]})
    tests = "import json, math\nimport w2s as M\nCAMS = json.loads(" + repr(json.dumps(cams)) + ")\n" + r'''

def close(a, b, tol=1e-6):
    if a is None or b is None:
        return a is None and b is None
    return len(a) == len(b) and all(abs(x - y) <= tol * max(1, abs(y)) for x, y in zip(a, b))


def proj_all(c):
    vp = M.compose(c["P"], c["V"])
    return [M.world_to_screen(p, vp, c["W"], c["H"]) for p in c["pts"]]


def test_mat_vec_orientation():
    m = [[1, 2, 3, 4], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    assert M.mat_vec(m, [1, 1, 1, 1]) == [10, 1, 1, 1]

def test_compose_order():
    a = [[1, 0, 0, 5], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]]
    s = [[2, 0, 0, 0], [0, 2, 0, 0], [0, 0, 2, 0], [0, 0, 0, 1]]
    # view = translate, proj = scale -> scale(translate(v))
    assert M.mat_vec(M.compose(s, a), [0, 0, 0, 1]) == [10, 0, 0, 1]

def test_center_of_view_hits_window_center():
    c = CAMS[0]
    vp = M.compose(c["P"], c["V"])
    V = c["V"]
    eye = [-sum(V[r][i] * V[r][3] for r in range(3)) for i in range(3)]
    fwd = [-V[2][0], -V[2][1], -V[2][2]]
    p = [eye[i] + 10 * fwd[i] for i in range(3)]
    s = M.world_to_screen(p, vp, c["W"], c["H"])
    assert s is not None and abs(s[0] - c["W"] / 2) < 1e-6 and abs(s[1] - c["H"] / 2) < 1e-6

def test_up_is_up():
    c = CAMS[1]
    vp = M.compose(c["P"], c["V"])
    V = c["V"]
    eye = [-sum(V[r][i] * V[r][3] for r in range(3)) for i in range(3)]
    fwd = [-V[2][0], -V[2][1], -V[2][2]]
    up = V[1][:3]
    lo = M.world_to_screen([eye[i] + 10 * fwd[i] for i in range(3)], vp, c["W"], c["H"])
    hi = M.world_to_screen([eye[i] + 10 * fwd[i] + up[i] for i in range(3)], vp, c["W"], c["H"])
    assert hi[1] < lo[1]

def test_behind_camera_none():
    for c in CAMS:
        got = proj_all(c)
        assert all((g is None) == (e is None) for g, e in zip(got, c["exp"]) if e is None)

def test_depth_01():
    for c in CAMS:
        for g in proj_all(c):
            if g is not None:
                assert 0 <= g[2] <= 1

def test_cam0_points():
    assert all(close(g, e) for g, e in zip(proj_all(CAMS[0]), CAMS[0]["exp"]))

def test_cam1_points():
    assert all(close(g, e) for g, e in zip(proj_all(CAMS[1]), CAMS[1]["exp"]))

def test_cam2_points():
    assert all(close(g, e) for g, e in zip(proj_all(CAMS[2]), CAMS[2]["exp"]))

def test_on_screen_edges():
    assert M.on_screen((0, 0), 100, 50) and not M.on_screen((100, 10), 100, 50) and not M.on_screen((10, 50), 100, 50)
    assert M.on_screen((99.999, 49.5), 100, 50) and not M.on_screen((4.9, 20), 100, 50, margin=5)
    assert not M.on_screen(None, 100, 50)

def test_screen_distance():
    c = CAMS[2]
    vp = M.compose(c["P"], c["V"])
    vis = [p for p, e in zip(c["pts"], c["exp"]) if e is not None]
    a, b = vis[0], vis[1]
    ea = M.world_to_screen(a, vp, c["W"], c["H"]); eb = M.world_to_screen(b, vp, c["W"], c["H"])
    d = M.screen_distance(a, b, vp, c["W"], c["H"])
    ia = [e for p, e in zip(c["pts"], c["exp"]) if p == a][0]; ib = [e for p, e in zip(c["pts"], c["exp"]) if p == b][0]
    assert abs(d - math.hypot(ia[0] - ib[0], ia[1] - ib[1])) < 1e-6
    hidden = [p for p, e in zip(c["pts"], c["exp"]) if e is None][0]
    assert M.screen_distance(a, hidden, vp, c["W"], c["H"]) is None
'''
    request = """The overlay draws boxes in the wrong places. Symptoms reported by testers:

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

Fix the module so it follows the conventions in its docstring."""
    prompt = ("You maintain the Python module `w2s.py` shown below.\n\n## Bug report\n\n" + request +
              "\n\n## Current `w2s.py`\n\n```python\n" + W3_ORIG + "```\n\n## What to return\n\nReturn the COMPLETE fixed "
              "`w2s.py` in a single ```python fenced block (a unified diff in a ```diff block is also accepted). Standard "
              "library only. Hidden tests will `import w2s`.\n")
    n_tests = tests.count("\ndef test_")
    spec = {"type": "code", "module": "w2s", "original": "original.py", "tests": "test_hidden.py", "n_tests": n_tests,
            "per_test": 20, "total_timeout": 120}
    write_task("w2s-03", "w2s", "fix a buggy world-to-screen module (6 classic bugs)", prompt, spec,
               "```python\n" + W3_REF + "```\n", wrong_answer="no idea",
               hidden_files={"original.py": W3_ORIG, "test_hidden.py": tests, "ref.py": W3_REF}, difficulty="medium")
    (TASKS / "w2s-03" / "ref" / "original.md").write_text("```python\n" + W3_ORIG + "```\n")
    return 0, 0


# ---------------------------------------------------------------- w2s-04 unproject pixel to ray
W4_REF = '''def _inv(m):
    n = 4
    a = [list(map(float, m[i])) + [1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(a[r][c]))
        a[c], a[p] = a[p], a[c]
        pv = a[c][c]
        a[c] = [x / pv for x in a[c]]
        for r in range(n):
            if r != c:
                f = a[r][c]
                a[r] = [x - f * y for x, y in zip(a[r], a[c])]
    return [row[n:] for row in a]


def _mv(m, v):
    return [sum(m[i][k] * v[k] for k in range(4)) for i in range(4)]


def screen_to_world_ray(sx, sy, view, proj, width, height):
    vp = [[sum(proj[i][k] * view[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
    inv = _inv(vp)
    nx = 2 * sx / width - 1
    ny = 1 - 2 * sy / height
    a = _mv(inv, [nx, ny, -1, 1]); b = _mv(inv, [nx, ny, 1, 1])
    a = [x / a[3] for x in a[:3]]; b = [x / b[3] for x in b[:3]]
    d = [y - x for x, y in zip(a, b)]
    l = sum(x * x for x in d) ** 0.5
    iv = _inv(view)
    origin = [iv[i][3] / iv[3][3] for i in range(3)]
    return (origin, [x / l for x in d])
'''


def w2s04():
    cases = []
    for _ in range(6):
        eye, tgt, fovy, W, H, n, f = rand_cam()
        V = gl_lookat(eye, tgt, [0, 1, 0]); P = gl_persp(fovy, W / H, n, f)
        for _ in range(5):
            sx = round(R.choice([R.uniform(0, W), 0.0, float(W), W / 2]), 3); sy = round(R.choice([R.uniform(0, H), 0.0, float(H)]), 3)
            cases.append([sx, sy, [[round(x, 12) for x in r] for r in V], [[round(x, 12) for x in r] for r in P], W, H])
    ns = {}
    exec(W4_REF, ns)
    exp = [[list(o), list(d)] for o, d in (ns["screen_to_world_ray"](*c) for c in cases)]
    prompt = ("Implement mouse picking: `screen_to_world_ray(sx, sy, view, proj, width, height)` in pure Python "
              "(standard library only, no numpy).\n\n"
              "- `view` and `proj` are 4x4 matrices given as nested lists of ROWS, acting on COLUMN vectors "
              "(`clip = proj @ view @ [x, y, z, 1]`). OpenGL conventions: right-handed, camera looks down -Z, "
              "NDC depth -1 (near plane) .. +1 (far plane). `proj` is a general perspective matrix (do not assume "
              "a particular field of view).\n"
              "- `(sx, sy)` are pixel coordinates as floats: (0, 0) is the top-left corner of the window, y grows "
              "downward, (width, height) is the bottom-right corner.\n\n"
              "Return `(origin, direction)`: `origin` is the camera's world-space position as a list of 3 floats, "
              "`direction` the UNIT vector (list of 3 floats) from the camera through that screen position, pointing into "
              "the scene.\n\nReturn the code in a ```python block. Graded on hidden cameras/pixels (tolerance 1e-6).")
    spec = {"type": "func", "func": "screen_to_world_ray", "cases": cases, "expected": exp, "tol": 1e-6}
    wrong = fence("python", W4_REF.replace("ny = 1 - 2 * sy / height", "ny = 2 * sy / height - 1"))
    write_task("w2s-04", "w2s", "unproject a pixel to a world-space ray", prompt, spec, fence("python", W4_REF),
               wrong_answer="Common mistake (no y flip):\n" + wrong, difficulty="medium")
    return 0, len(exp)


# ---------------------------------------------------------------- w2s-05 build camera from Source-like angles
W5_REF = '''import math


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
'''


def w2s05():
    ns = {}
    exec(W5_REF, ns)
    cases = []
    for k in range(8):
        cam = {"pos": [round(R.uniform(-2000, 2000), 2), round(R.uniform(-2000, 2000), 2), round(R.uniform(0, 300), 2)],
               "yaw": round(R.uniform(-180, 180), 2), "pitch": round(R.uniform(-60, 60), 2),
               "roll": round(R.choice([0.0, 0.0, R.uniform(-30, 30)]), 2),
               "fov": round(R.uniform(70, 110) if k % 2 == 0 else R.uniform(45, 75), 2),
               "fov_axis": "horizontal" if k % 2 == 0 else "vertical", "near": 4.0, "far": 8000.0}
        W, H = R.choice([(1920, 1080), (1600, 900), (1280, 1024)])
        yaw, pitch, roll = (math.radians(cam[x]) for x in ("yaw", "pitch", "roll"))
        for j in range(7):
            # random point around the camera's view direction
            fwd = [math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), -math.sin(pitch)]
            dist = [R.uniform(10, 3000), R.uniform(10, 3000), -R.uniform(10, 500), R.uniform(0.5, 3.9), 9000.0, R.uniform(50, 800), R.uniform(50, 800)][j]
            spread = 0.6 * dist if j not in (3,) else 0.1
            p = [round(cam["pos"][i] + fwd[i] * dist + R.uniform(-spread, spread), 3) for i in range(3)]
            cases.append([cam, p, W, H])
    exp = [ns["project"](*c) for c in cases]
    exp = [list(e) if e else None for e in exp]
    prompt = ("Write `project(cam, point, width, height)` for a Source-engine-like game (pure Python, standard library only).\n\n"
              "World axes: Z is up; a camera with all angles 0 looks along +X, with +Y to its LEFT and +Z up "
              "(right-handed). Angles are in degrees:\n"
              "- `yaw` rotates about world +Z; positive yaw turns LEFT (counter-clockwise seen from above), so yaw = 90 looks along +Y.\n"
              "- `pitch` is positive when looking DOWN (pitch = 90 looks straight down -Z).\n"
              "- `roll` is about the view direction; positive roll rotates the camera's LEFT side UP (the image rotates "
              "clockwise on screen).\n"
              "- The camera orientation is obtained by applying roll first, then pitch, then yaw, each as a rotation of "
              "the camera's body (equivalently R = Rz(yaw) * Ry(pitch) * Rx(roll), with the standard right-handed "
              "rotation matrices and pitch sign as defined above).\n\n"
              "`cam` is a dict: `pos` [x, y, z], `yaw`, `pitch`, `roll`, `fov` (full angle in degrees), `fov_axis` "
              "(\"horizontal\" or \"vertical\": which screen axis `fov` spans; the other follows from the aspect ratio "
              "width/height with square pixels), `near`, `far`. A point is visible in depth when its distance ALONG "
              "the view direction d satisfies near <= d <= far; otherwise return None. Otherwise return `(sx, sy)` "
              "pixel coordinates: origin at the top-left corner, y down; the left edge of the field of view maps to 0 "
              "and the right edge to `width`, the top edge to 0 and the bottom to `height` (no lateral clipping).\n\n"
              "Return the function in a ```python block. Graded on hidden cameras and points (tolerance 1e-6 relative).")
    spec = {"type": "func", "func": "project", "cases": cases, "expected": exp, "tol": 1e-6, "none_weight": 0.25}
    wrong = fence("python", W5_REF.replace("Ry = [[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]]", "Ry = [[cp, 0, -sp], [0, 1, 0], [sp, 0, cp]]"))
    write_task("w2s-05", "w2s", "build camera from yaw/pitch/roll + FOV axis, then project", prompt, spec,
               fence("python", W5_REF), wrong_answer="Common mistake (pitch sign):\n" + wrong, difficulty="hard")
    return sum(e is None for e in exp), len(exp)


if __name__ == "__main__":
    for fn in (w2s01, w2s02, w2s03, w2s04, w2s05):
        print(fn.__name__, "none/total =", fn())
