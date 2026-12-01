"""Reference solution for biglog: an independent parse of app.log (not gen.answers). Run: python3 apply.py WORKDIR"""
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

w = Path(sys.argv[1])
lines = (w / "app.log").read_text(errors="replace").split("\n")
reqs, fails, minutes, exc = [], Counter(), Counter(), Counter()
for i, l in enumerate(lines):
    p = l.split(" ")
    if len(p) > 3 and p[1] == "INFO" and p[2] == "req" and p[0].endswith("Z"):
        kv = {}
        for x in p[3:]:
            if "=" in x:
                k, v = x.split("=", 1)
                kv[k] = v
        if all(kv.get(k) for k in ("id", "user", "path", "status", "ms")):
            reqs.append((kv["id"], kv["path"], int(kv["status"]), int(kv["ms"])))
            minutes[p[0][:16]] += 1
    elif len(p) > 3 and p[1] == "WARN" and p[2] == "auth" and "result=fail" in p:
        fails[[x for x in p if x.startswith("user=")][0][5:]] += 1
    elif l == "Traceback (most recent call last):":
        j = i + 1
        while lines[j][:1] == " ":
            j += 1
        exc[lines[j].split(":", 1)[0]] += 1
five = [r for r in reqs if r[2] >= 500]
bp = Counter(r[1] for r in five)
o = sorted(r[3] for r in reqs if r[1] == "/api/orders" and r[2] == 200)
ans = {"q1": len(five), "q2": min(bp, key=lambda k: (-bp[k], k)), "q3": o[math.ceil(0.95 * len(o)) - 1],
       "q4": min(fails, key=lambda u: (-fails[u], int(u[1:]))), "q5": exc["ValueError"],
       "q6": min(minutes, key=lambda m: (-minutes[m], m)), "q7": len(reqs) - len({r[0] for r in reqs})}
(w / "answers.json").write_text(json.dumps(ans))
