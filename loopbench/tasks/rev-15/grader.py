import sys, json, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import lbcommon as C

# the validator is OUR code; the model's keys are only passed to it as strings
AL = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

def valid(key: str) -> bool:
    parts = key.split("-")
    if len(parts) != 3 or any(len(p) != 4 for p in parts):
        return False
    try:
        v = [AL.index(c) for c in "".join(parts)]
    except ValueError:
        return False
    if sum(v[:4]) % 32 != v[11]:
        return False
    if (v[4] * v[5] + v[6]) % 32 != v[10]:
        return False
    x = 0
    for c in v[:8]:
        x = (x * 7 + c) % 31
    if x != v[8]:
        return False
    return v[9] == (v[0] ^ v[7])

REQ = [("k1", lambda k: k.startswith("LUMA-")), ("k2", lambda k: k.startswith("BNCH-")),
       ("k3", lambda k: k.startswith("ZZZZ-")), ("k4", lambda k: k[5:9] == "9999")]


def grade(content, tdir):
    ans = C.extract_json(content) or {}
    subs, keys = {}, set()
    for name, req in REQ:
        k = ans.get(name)
        ok = isinstance(k, str) and len(k) == 14 and req(k) and valid(k) and k not in keys
        if ok:
            keys.add(k)
        subs[name] = float(ok)
    return {"score": sum(subs.values()) / len(REQ), "subs": subs, "notes": ""}
