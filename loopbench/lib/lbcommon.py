"""Shared helpers for loopbench: answer extraction, docker sandbox, generic graders.

Model-written code is ONLY ever executed inside a throwaway docker container
(no network, 1 GB RAM, 2 CPUs, 256 pids). Our own grader logic runs on the host
but treats model output strictly as data.
"""
import json, os, re, shutil, subprocess, tempfile, uuid, importlib.util, difflib
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS = ROOT / "tasks"
PY_IMAGE = os.environ.get("LOOPBENCH_PY_IMAGE", "python:3.12-slim")
GCC_IMAGE = os.environ.get("LOOPBENCH_GCC_IMAGE", "gcc:14")

# ----------------------------------------------------------------- extraction
THINK_RE = re.compile(r"<think>.*?</think>", re.S)


def strip_think(text: str) -> str:
    if not text:
        return ""
    text = THINK_RE.sub("", text)
    if "</think>" in text:  # unbalanced: everything before </think> is thinking
        text = text.split("</think>")[-1]
    return text


FENCE_RE = re.compile(r"```([A-Za-z0-9_+-]*)[ \t]*\n(.*?)```", re.S)


def fenced_blocks(text):
    return [(m.group(1).lower(), m.group(2)) for m in FENCE_RE.finditer(text or "")]


def _json_candidates(text):
    for lang, body in reversed(fenced_blocks(text)):
        if lang in ("json", ""):
            yield body
    # balanced-brace scan from the end
    s = text or ""
    ends = [i for i, c in enumerate(s) if c == "}"]
    for e in reversed(ends[-200:]):
        depth = 0
        for i in range(e, -1, -1):
            if s[i] == "}":
                depth += 1
            elif s[i] == "{":
                depth -= 1
                if depth == 0:
                    yield s[i:e + 1]
                    break


def extract_json(text):
    """Return the last parseable JSON object in text (fenced block preferred)."""
    for cand in _json_candidates(text):
        cand = cand.strip()
        for attempt in (cand, re.sub(r",\s*([}\]])", r"\1", cand)):
            try:
                v = json.loads(attempt)
                if isinstance(v, dict):
                    return v
            except Exception:
                pass
    return None


def extract_python(text, must_contain=None):
    """Longest python fenced block (optionally containing a marker string)."""
    blocks = [b for lang, b in fenced_blocks(text) if lang in ("python", "py", "python3", "")]
    if must_contain:
        pref = [b for b in blocks if must_contain in b]
        blocks = pref or blocks
    if not blocks:
        return None
    return max(blocks, key=len)


def extract_diff(text):
    for lang, b in reversed(fenced_blocks(text)):
        if lang in ("diff", "patch", "udiff") or (b.lstrip().startswith(("---", "@@")) and "\n@@" in "\n" + b):
            return b
    return None


def apply_unified_diff(original: str, diff: str):
    """Tolerant unified-diff applier: locate each hunk's old text by content."""
    lines = original.splitlines()
    hunks, cur = [], None
    for ln in diff.splitlines():
        if ln.startswith("@@"):
            cur = {"old": [], "new": []}
            hunks.append(cur)
        elif cur is None or ln.startswith(("---", "+++")):
            continue
        elif ln.startswith("+"):
            cur["new"].append(ln[1:])
        elif ln.startswith("-"):
            cur["old"].append(ln[1:])
        elif ln.startswith("\\"):
            continue
        else:
            t = ln[1:] if ln.startswith(" ") else ln
            cur["old"].append(t)
            cur["new"].append(t)
    pos = 0
    for h in hunks:
        old = h["old"]
        n = len(old)
        found = -1
        for start in list(range(pos, len(lines) - n + 1)) + list(range(0, pos)):
            if [x.rstrip() for x in lines[start:start + n]] == [x.rstrip() for x in old]:
                found = start
                break
        if found < 0:
            return None
        lines[found:found + n] = h["new"]
        pos = found + len(h["new"])
    return "\n".join(lines) + "\n"


def extract_module(text, original=None, marker=None):
    """Full file in a python block, or a unified diff against `original`."""
    code = extract_python(text, marker)
    d = extract_diff(text)
    if d and original is not None and (code is None or len(code) < 0.5 * len(original)):
        patched = apply_unified_diff(original, d)
        if patched:
            return patched, "diff"
    if code:
        return code, "file"
    return None, "none"


# ----------------------------------------------------------------- sandbox
def sandbox_run(files: dict, cmd: list, timeout=60, image=None, mem="1g"):
    """Run cmd inside docker with `files` (name->str/bytes) in /w. Returns dict."""
    image = image or PY_IMAGE
    tmp = Path(tempfile.mkdtemp(prefix="lb-sbx-"))
    try:
        for name, content in files.items():
            p = tmp / name
            p.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(content, bytes):
                p.write_bytes(content)
            else:
                p.write_text(content)
        os.chmod(tmp, 0o777)
        for p in tmp.rglob("*"):
            os.chmod(p, 0o777 if p.is_dir() else 0o666)
        name = "lb-" + uuid.uuid4().hex[:12]
        dcmd = ["docker", "run", "--rm", "--name", name, "--network", "none",
                "--memory", mem, "--memory-swap", mem, "--cpus", "2", "--pids-limit", "256",
                "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                "--user", "65534:65534", "-e", "HOME=/tmp", "-e", "PYTHONDONTWRITEBYTECODE=1",
                "--tmpfs", "/tmp:rw,size=64m",
                "-v", f"{tmp}:/w:rw", "-w", "/w", image,
                "timeout", "-s", "KILL", str(int(timeout)), *cmd]
        try:
            r = subprocess.run(dcmd, capture_output=True, timeout=timeout + 30)
            out = {"rc": r.returncode, "stdout": r.stdout.decode("utf8", "replace")[-200000:],
                   "stderr": r.stderr.decode("utf8", "replace")[-20000:], "timeout": r.returncode == 137}
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "kill", name], capture_output=True)
            out = {"rc": -9, "stdout": "", "stderr": "host timeout", "timeout": True}
        res_file = tmp / "result.json"
        if res_file.exists():
            try:
                out["result"] = json.loads(res_file.read_text())
            except Exception:
                out["result"] = None
        return out
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


TEST_RUNNER = r'''
import json, sys, signal, traceback, importlib, time
sys.path.insert(0, "/w")
PER_TEST = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
res = {"tests": {}, "import_error": None}
class TO(Exception): pass
def _alarm(*a): raise TO("per-test timeout")
signal.signal(signal.SIGALRM, _alarm)
try:
    signal.setitimer(signal.ITIMER_REAL, PER_TEST)
    mod = importlib.import_module(sys.argv[1])
    signal.setitimer(signal.ITIMER_REAL, 0)
except BaseException as e:
    signal.setitimer(signal.ITIMER_REAL, 0)
    res["import_error"] = "".join(traceback.format_exception_only(type(e), e))[-2000:]
    json.dump(res, open("/w/result.json", "w")); sys.exit(0)
names = [n for n in dir(mod) if n.startswith("test_") and callable(getattr(mod, n))]
names.sort(key=lambda n: getattr(getattr(mod, n), "__code__", None) and getattr(mod, n).__code__.co_firstlineno or 0)
for n in names:
    t0 = time.time()
    try:
        signal.setitimer(signal.ITIMER_REAL, PER_TEST)
        getattr(mod, n)()
        signal.setitimer(signal.ITIMER_REAL, 0)
        res["tests"][n] = {"ok": True, "t": round(time.time()-t0, 3)}
    except BaseException as e:
        signal.setitimer(signal.ITIMER_REAL, 0)
        res["tests"][n] = {"ok": False, "t": round(time.time()-t0, 3),
                           "err": "".join(traceback.format_exception_only(type(e), e))[-500:]}
    json.dump(res, open("/w/result.json", "w"))
json.dump(res, open("/w/result.json", "w"))
'''


def run_hidden_tests(files: dict, test_module: str, per_test=10, total_timeout=120, image=None):
    files = dict(files)
    files["_lb_runner.py"] = TEST_RUNNER
    r = sandbox_run(files, ["python", "-I", "/w/_lb_runner.py", test_module, str(per_test)],
                    timeout=total_timeout, image=image)
    return r


# ----------------------------------------------------------------- comparisons
def norm_str(s):
    return re.sub(r"\s+", " ", str(s)).strip().lower()


def to_fraction(v):
    if isinstance(v, bool):
        raise ValueError
    if isinstance(v, (int, float)):
        return Fraction(v).limit_denominator(10**12)
    s = str(v).strip().replace(" ", "")
    return Fraction(s)


def compare(got, exp, how="exact", tol=None):
    """Return credit 0..1 for one sub-answer."""
    try:
        if got is None:
            return 0.0
        if how == "exact":
            return float(got == exp or norm_str(got) == norm_str(exp))
        if how == "str":
            return float(norm_str(got) == norm_str(exp))
        if how == "int":
            return float(int(str(got).strip().replace(",", "").replace("_", ""), 0) == int(exp))
        if how == "hex":  # address-like: compare as ints
            g = str(got).strip().lower()
            gi = int(g, 16) if not g.isdigit() or g.startswith("0x") else int(g, 16)
            return float(gi in (exp if isinstance(exp, list) else [exp]))
        if how == "frac":
            return float(to_fraction(got) == to_fraction(exp))
        if how == "num":
            g = float(str(got).replace(",", ""))
            e = float(exp)
            t = tol if tol is not None else 1e-6
            return float(abs(g - e) <= t * max(1.0, abs(e)))
        if how == "set":
            return float(set(map(norm_str, got)) == set(map(norm_str, exp)))
        if how == "list":
            return float([norm_str(x) for x in got] == [norm_str(x) for x in exp])
        if how == "intlist":
            return float([int(x) for x in got] == [int(x) for x in exp])
        if how == "chars":  # partial per character position
            g, e = str(got), str(exp)
            if not e:
                return float(g == e)
            hit = sum(1 for a, b in zip(g, e) if a == b)
            return hit / max(len(e), len(g))
        if how == "ratio":
            return difflib.SequenceMatcher(None, str(got), str(exp)).ratio() if str(got) != str(exp) else 1.0
        if how == "oneof":
            return float(norm_str(got) in [norm_str(x) for x in exp])
    except Exception:
        return 0.0
    raise ValueError(how)


def json_answer_grade(content, spec):
    """spec: {"parts": [{"key":..., "expected":..., "how":..., "weight":1, "tol":...}]}"""
    ans = extract_json(content)
    subs = {}
    if ans is None:
        return {"score": 0.0, "subs": {p["key"]: 0.0 for p in spec["parts"]}, "notes": "no JSON answer found"}
    lower = {str(k).lower(): v for k, v in ans.items()}
    tot = wsum = 0.0
    for p in spec["parts"]:
        got = ans.get(p["key"], lower.get(p["key"].lower()))
        c = compare(got, p["expected"], p.get("how", "exact"), p.get("tol"))
        w = p.get("weight", 1.0)
        subs[p["key"]] = round(c, 4)
        tot += c * w
        wsum += w
    return {"score": tot / wsum, "subs": subs, "notes": ""}


# ----------------------------------------------------------------- task loading
def load_task(tdir):
    tdir = Path(tdir)
    meta = json.loads((tdir / "task.json").read_text())
    meta["dir"] = str(tdir)
    meta["prompt"] = (tdir / "prompt.md").read_text()
    return meta


def load_grader(tdir):
    tdir = Path(tdir)
    spec = importlib.util.spec_from_file_location(f"grader_{tdir.name.replace('-', '_')}", tdir / "grader.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def grade_output(tdir, content, reasoning=""):
    """content: final answer text (thinking already separated)."""
    g = load_grader(tdir)
    content = strip_think(content or "")
    try:
        r = g.grade(content, Path(tdir))
    except Exception as e:  # grader bug must not crash the run
        r = {"score": 0.0, "subs": {}, "notes": f"grader exception: {type(e).__name__}: {e}"}
    r["score"] = max(0.0, min(1.0, float(r.get("score", 0.0))))
    return r


TRUNCATED = ("length", "timeout", "error")


def grade_full(tdir, content, reasoning="", finish_reason=None):
    """Grade the final content; if the generation was truncated, also grade the reasoning text and keep the better
    score, so sub-answers the model already produced (JSON block / code) still earn partial credit. Credit found only
    in the reasoning is multiplied by LOOPBENCH_FALLBACK_WEIGHT (default 0.5): an answer never delivered is worth less."""
    g = grade_output(tdir, content)
    g["source"] = "content"
    if finish_reason in TRUNCATED and g["score"] < 1.0 and (reasoning or "").strip():
        g2 = grade_output(tdir, reasoning)
        w = float(os.environ.get("LOOPBENCH_FALLBACK_WEIGHT", "0.5"))
        if g2["score"] * w > g["score"]:
            g2["fallback_raw"] = g2["score"]
            g2["score"] = g2["score"] * w
            g2["source"] = "reasoning-fallback"
            g2["notes"] = (f"[truncated: graded from reasoning, raw {g2['fallback_raw']:.3f} x {w}] "
                           + (g2.get("notes") or ""))
            g = g2
    return g
