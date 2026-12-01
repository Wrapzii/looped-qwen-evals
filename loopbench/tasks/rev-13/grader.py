import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import lbcommon as C


def grade(content, tdir):
    spec = json.loads((Path(tdir) / "hidden" / "spec.json").read_text())
    exp = spec["parts"][0]["expected"]
    ans = C.extract_json(content) or {}
    got = ans.get("out")
    if not isinstance(got, list):
        return {"score": 0.0, "subs": {}, "notes": "no list"}
    subs = {}
    hit = 0
    for i, e in enumerate(exp):
        try:
            ok = i < len(got) and int(got[i]) == e
        except Exception:
            ok = False
        subs[f"pos{i}"] = float(ok)
        hit += ok
    score = hit / max(len(exp), len(got))
    return {"score": score, "subs": subs, "notes": ""}
