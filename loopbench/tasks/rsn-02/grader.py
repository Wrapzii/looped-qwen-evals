import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import lbcommon as C


def spec_of(tdir):
    return json.loads((Path(tdir) / "hidden" / "spec.json").read_text())


def grade(content, tdir):
    sp = spec_of(tdir)
    jobs = {j["id"]: j for j in sp["jobs"]}
    opt = sp["opt"]
    ans = C.extract_json(content) or {}
    subs = {"order_cost": 0.0, "claimed_cost": 0.0}
    order = ans.get("order")
    if isinstance(order, list) and sorted(map(str, order)) == sorted(jobs):
        t = c = 0
        for j in order:
            t += jobs[j]["p"]; c += jobs[j]["w"] * max(0, t - jobs[j]["d"])
        # full credit at optimum, decaying with excess cost
        subs["order_cost"] = 1.0 if c == opt else max(0.0, 1 - (c - opt) / max(opt, 1)) * 0.6
        try:
            subs["claimed_cost"] = float(int(ans.get("total_cost")) == c and c == opt)
        except Exception:
            pass
    return {"score": 0.7 * subs["order_cost"] + 0.3 * subs["claimed_cost"], "subs": subs, "notes": ""}
