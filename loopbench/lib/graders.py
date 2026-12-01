"""Generic graders driven by tasks/<id>/hidden/spec.json.

spec types:
  json  : {"type":"json","parts":[{key,expected,how,weight,tol}]}
  code  : {"type":"code","module":"name","original":"original.py","tests":"test_hidden.py",
           "per_test":10}  -> score = passed/total hidden tests (run in docker)
  func  : {"type":"func","func":"f","cases":[[args...],...],"expected":[...],
           "argconv":null|"bytes","weight":0.7,"parts":[...json parts...]}
           -> model's python block run in docker on hidden inputs; plus optional JSON parts
"""
import json
from pathlib import Path
import lbcommon as C

FUNC_HARNESS = r'''
import json, sys, signal
sys.setrecursionlimit(10000)
class TO(Exception): pass
def _alarm(*a): raise TO()
signal.signal(signal.SIGALRM, _alarm)
spec = json.load(open("/w/cases.json"))
res = {"load_error": None, "out": []}
ns = {"__name__": "answer"}
try:
    signal.alarm(10)
    exec(compile(open("/w/answer.py").read(), "answer.py", "exec"), ns)
    signal.alarm(0)
    f = ns[spec["func"]]
except BaseException as e:
    signal.alarm(0)
    res["load_error"] = repr(e)[:500]
    json.dump(res, open("/w/result.json", "w")); sys.exit(0)
def conv(a):
    if spec.get("argconv") == "bytes" and isinstance(a, str):
        return a.encode("latin1")
    return a
for args in spec["cases"]:
    try:
        signal.alarm(3)
        v = f(*[conv(a) for a in args])
        signal.alarm(0)
        if isinstance(v, bytes): v = v.decode("latin1")
        def norm(x):
            if isinstance(x, (tuple, list)): return [norm(y) for y in x]
            if hasattr(x, "tolist"): return norm(x.tolist())
            if type(x).__name__.startswith(("float", "int")) and not isinstance(x, (int, float)): return float(x)
            return x
        v = norm(v)
        json.dumps(v)
        res["out"].append({"ok": True, "v": v})
    except BaseException as e:
        signal.alarm(0)
        res["out"].append({"ok": False, "err": repr(e)[:200]})
json.dump(res, open("/w/result.json", "w"))
'''


def approx(a, b, tol):
    """Recursive comparison with absolute+relative tolerance (tol=None -> exact)."""
    if tol is None:
        return a == b or (isinstance(b, float) and isinstance(a, (int, float)) and abs(a - b) < 1e-9)
    if b is None or a is None:
        return a is None and b is None
    if isinstance(b, (list, tuple)):
        return isinstance(a, (list, tuple)) and len(a) == len(b) and all(approx(x, y, tol) for x, y in zip(a, b))
    if isinstance(b, bool) or isinstance(a, bool):
        return a == b
    if isinstance(b, (int, float)):
        return isinstance(a, (int, float)) and abs(a - b) <= tol * max(1.0, abs(b))
    return a == b


def load_spec(tdir):
    return json.loads((Path(tdir) / "hidden" / "spec.json").read_text())


def grade_code(content, tdir, spec):
    tdir = Path(tdir)
    original = (tdir / "hidden" / spec.get("original", "original.py")).read_text()
    code, how = C.extract_module(content, original, spec.get("marker"))
    if not code:
        return {"score": 0.0, "subs": {}, "notes": "no code found"}
    files = {spec["module"] + ".py": code,
             "test_hidden.py": (tdir / "hidden" / spec.get("tests", "test_hidden.py")).read_text()}
    for extra in spec.get("extra_files", []):
        files[extra] = (tdir / "hidden" / extra).read_text()
    r = C.run_hidden_tests(files, "test_hidden", per_test=spec.get("per_test", 10),
                           total_timeout=spec.get("total_timeout", 150))
    res = r.get("result")
    if not res:
        return {"score": 0.0, "subs": {}, "notes": f"runner failed rc={r['rc']} {r['stderr'][-300:]}", "extract": how}
    if res.get("import_error"):
        return {"score": 0.0, "subs": {}, "notes": "import error: " + res["import_error"][-300:], "extract": how}
    tests = res["tests"]
    n_total = spec.get("n_tests") or len(tests)
    passed = sum(1 for t in tests.values() if t["ok"])
    subs = {k: (1.0 if v["ok"] else 0.0) for k, v in tests.items()}
    fails = {k: v.get("err", "")[:160] for k, v in tests.items() if not v["ok"]}
    return {"score": passed / max(1, n_total), "subs": subs, "notes": json.dumps(fails)[:1500], "extract": how}


def grade_func(content, tdir, spec):
    code = C.extract_python(content, "def " + spec["func"])
    w = spec.get("weight", 1.0) if spec.get("parts") else 1.0
    out = {"subs": {}, "notes": ""}
    fscore = 0.0
    if code:
        files = {"answer.py": code, "cases.json": json.dumps(spec), "h.py": FUNC_HARNESS}
        r = C.sandbox_run(files, ["python", "-I", "/w/h.py"], timeout=90)
        res = r.get("result")
        if res and not res.get("load_error"):
            ok = [bool(o["ok"] and approx(o["v"], e, spec.get("tol"))) for o, e in zip(res["out"], spec["expected"])]
            nw = spec.get("none_weight")
            if nw is not None:  # score "should be None" cases separately so trivially-None answers don't dominate
                vis = [k for k, e in zip(ok, spec["expected"]) if e is not None]
                non = [k for k, e in zip(ok, spec["expected"]) if e is None]
                fv = sum(vis) / max(1, len(vis)); fn = sum(non) / max(1, len(non))
                out["subs"]["visible_cases"] = round(fv, 4); out["subs"]["none_cases"] = round(fn, 4)
                fscore = (1 - nw) * fv + nw * fn
            else:
                fscore = sum(ok) / len(spec["expected"])
        else:
            out["notes"] += f"func load failed: {(res or {}).get('load_error') or r['stderr'][-200:]}; "
    else:
        out["notes"] += "no python function found; "
    out["subs"]["func_hidden_inputs"] = round(fscore, 4)
    if spec.get("parts"):
        j = C.json_answer_grade(content, spec)
        out["subs"].update(j["subs"])
        out["notes"] += j["notes"]
        out["score"] = w * fscore + (1 - w) * j["score"]
    else:
        out["score"] = fscore
    return out


def auto_grade(content, tdir):
    spec = load_spec(tdir)
    t = spec["type"]
    if t == "json":
        return C.json_answer_grade(content, spec)
    if t == "code":
        return grade_code(content, tdir, spec)
    if t == "func":
        return grade_func(content, tdir, spec)
    raise ValueError(t)
