import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import lbcommon as C


def spec_of(tdir):
    return json.loads((Path(tdir) / "hidden" / "spec.json").read_text())


def grade(content, tdir):
    sp = spec_of(tdir)
    W, T, cost, opt = sp["W"], sp["T"], sp["cost"], sp["opt"]
    ans = C.extract_json(content) or {}
    subs = {"unconstrained": 0.0, "assignment": 0.0, "claimed": 0.0}
    try:
        subs["unconstrained"] = float(int(ans.get("unconstrained_min")) == sp["uncon"])
    except Exception:
        pass
    a = ans.get("assignment")
    try:
        p = [T.index(str(a[w]).strip()) for w in W]
        if len(set(p)) == 6 and abs(p[0] - p[1]) != 1:
            c = sum(cost[i][p[i]] for i in range(6))
            subs["assignment"] = 1.0 if c == opt else max(0.0, 1 - (c - opt) / opt) * 0.5
            subs["claimed"] = float(int(ans.get("total_cost")) == c == opt)
    except Exception:
        pass
    return {"score": 0.3 * subs["unconstrained"] + 0.5 * subs["assignment"] + 0.2 * subs["claimed"], "subs": subs, "notes": ""}
