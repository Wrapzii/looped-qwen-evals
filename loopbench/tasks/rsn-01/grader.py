import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import lbcommon as C


def spec_of(tdir):
    return json.loads((Path(tdir) / "hidden" / "spec.json").read_text())


def grade(content, tdir):
    exp = spec_of(tdir)["expected"]
    ans = C.extract_json(content) or {}
    subs = {}
    for p, (slot, room) in exp.items():
        g = ans.get(p)
        c = 0.0
        try:
            if int(g[0]) == slot: c += 0.5
            if str(g[1]).strip().lower() == room.lower(): c += 0.5
        except Exception:
            pass
        subs[p] = c
    return {"score": sum(subs.values()) / len(exp), "subs": subs, "notes": ""}
