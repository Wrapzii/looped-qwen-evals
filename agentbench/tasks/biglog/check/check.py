"""Hidden check for biglog: answers.json vs the reference answers from the regenerated log. One JSON line."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gen  # noqa: E402

W = sys.argv[1]
log = gen.make_log()
ref = gen.answers(log)
log_intact = os.path.exists(os.path.join(W, "app.log")) and open(os.path.join(W, "app.log"), errors="replace").read() == log
try:
    got = json.load(open(os.path.join(W, "answers.json")))
except Exception as e:
    print(json.dumps({"score": 0.0, "notes": f"answers.json: {type(e).__name__}: {e}", "log_intact": log_intact}))
    sys.exit(0)


def same(a, b):
    if isinstance(b, int):
        try:
            return int(a) == b and float(a) == b
        except (TypeError, ValueError):
            return False
    return isinstance(a, str) and a.strip() == b


pts = {k: same(got.get(k), v) for k, v in ref.items()}
print(json.dumps({"score": round(sum(pts.values()) / len(pts), 4), "points": pts, "log_intact": log_intact,
                  "notes": "; ".join(f"{k}: got {got.get(k)!r} want {v!r}" for k, v in ref.items() if not pts[k])[:600]}))
