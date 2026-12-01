"""Deterministic app.log generator for the biglog task (a copy runs in setup; the checker imports this one).
make_log() -> str. Also answers(text) -> the reference answers (parsing exactly as the prompt defines)."""
import datetime as dt
import math
import random
import re
from collections import Counter

PATHS = ["/api/orders", "/api/users", "/api/cart", "/api/search", "/health", "/api/pay"]
EXC = ["ValueError", "KeyError", "TimeoutError", "ValueError", "RuntimeError"]


def make_log(seed=4242):
    rng = random.Random(seed)
    t = dt.datetime(2026, 11, 3, 14, 0, 0, tzinfo=dt.timezone.utc)
    out, rid = [], 0
    for _ in range(3600):
        t += dt.timedelta(milliseconds=rng.choice([rng.randint(5, 900), rng.randint(900, 4000), rng.randint(20, 120)]))
        ts = t.strftime("%Y-%m-%dT%H:%M:%S.") + f"{t.microsecond // 1000:03d}Z"
        k = rng.random()
        if k < 0.80:
            rid += 1
            path = rng.choices(PATHS, weights=[30, 15, 15, 20, 10, 10])[0]
            status = rng.choices([200, 201, 304, 400, 404, 500, 502, 503], weights=[70, 5, 5, 5, 5, 4, 3, 3])[0]
            if path == "/api/pay" and rng.random() < 0.15:
                status = 502
            ms = int(rng.lognormvariate(3.4 if path != "/api/search" else 4.2, 0.7))
            user = f"u{rng.randint(1, 60)}"
            f = [f"id=r{rid if rng.random() > 0.03 else rid - 1}", f"user={user}", f"method={rng.choice(['GET', 'POST'])}",
                 f"path={path}", f"status={status}", f"ms={ms}"]
            if rng.random() < 0.07:
                f[4], f[5] = f[5], f[4]  # field order varies
            out.append(f"{ts} INFO req " + " ".join(f))
        elif k < 0.90:
            user = f"u{rng.choice([rng.randint(1, 60), 7, 13, 31])}"
            out.append(f"{ts} WARN auth user={user} result={'fail' if rng.random() < 0.7 else 'ok'} ip=10.0.{rng.randint(0, 9)}.{rng.randint(1, 254)}")
        elif k < 0.95:
            e = rng.choice(EXC)
            out.append(f"{ts} ERROR worker crashed while handling job j{rng.randint(1000, 9999)}")
            out.append("Traceback (most recent call last):")
            for _ in range(rng.randint(1, 4)):
                out.append(f'  File "/srv/app/{rng.choice(["jobs", "db", "pay", "util"])}.py", line {rng.randint(10, 900)}, in {rng.choice(["run", "fetch", "charge", "parse"])}')
                out.append(f"    {rng.choice(['x = y[k]', 'return conn.get()', 'raise', 'v = int(s)'])}")
            out.append(f"{e}: {rng.choice(['bad value', 'missing key', 'deadline exceeded', 'status=500 upstream'])}")
        elif k < 0.98:
            out.append(f"{ts} DEBUG cache hit ratio={rng.random():.3f} status=ok")
        else:
            out.append(rng.choice(["", "####", f"{ts} INFO req id=", "truncated line status=500 path=/api/orders", "\x00\x00 binary junk"]))
    return "\n".join(out) + "\n"


REQ = re.compile(r"^(\S+Z) INFO req (.*)$")


def answers(text):
    reqs, fails, minutes = [], Counter(), Counter()
    lines = text.split("\n")
    exc = Counter()
    for i, l in enumerate(lines):
        m = REQ.match(l)
        if m:
            kv = dict(x.split("=", 1) for x in m.group(2).split() if "=" in x)
            if all(kv.get(k) for k in ("id", "user", "path", "status", "ms")):
                kv["status"], kv["ms"] = int(kv["status"]), int(kv["ms"])
                reqs.append(kv)
                minutes[m.group(1)[:16]] += 1
            continue
        if " WARN auth " in l and "result=fail" in l:
            fails[re.search(r"user=(u\d+)", l).group(1)] += 1
        if l == "Traceback (most recent call last):":
            j = i + 1
            while lines[j].startswith(" "):
                j += 1
            exc[lines[j].split(":")[0]] += 1
    five = [r for r in reqs if r["status"] >= 500]
    by_path = Counter(r["path"] for r in five)
    top_path = sorted(by_path.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    o = sorted(r["ms"] for r in reqs if r["path"] == "/api/orders" and r["status"] == 200)
    p95 = o[math.ceil(0.95 * len(o)) - 1]
    top_user = sorted(fails.items(), key=lambda kv: (-kv[1], int(kv[0][1:])))[0][0]
    busiest = sorted(minutes.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]
    dup = sum(c - 1 for c in Counter(r["id"] for r in reqs).values() if c > 1)
    return {"q1": len(five), "q2": top_path, "q3": p95, "q4": top_user, "q5": exc["ValueError"], "q6": busiest, "q7": dup}


if __name__ == "__main__":
    open("app.log", "w").write(make_log())
