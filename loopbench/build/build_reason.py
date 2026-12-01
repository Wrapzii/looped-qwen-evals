"""Build reasoning tasks (rsn-01..rsn-15). All answers computed by brute force / exact arithmetic here."""
import itertools, json, math, random, heapq
from fractions import Fraction as F
from pathlib import Path
from bcommon import write_task, json_footer

R = random.Random(4242)


def fence(lang, s):
    return f"```{lang}\n{s.rstrip()}\n```"


CUSTOM_HEAD = '''import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import lbcommon as C


def spec_of(tdir):
    return json.loads((Path(tdir) / "hidden" / "spec.json").read_text())
'''


# ---------------------------------------------------------------- rsn-01 slot/room constraint puzzle
def rsn01():
    people = ["Ana", "Ben", "Cyd", "Dov", "Eli", "Fay"]
    rooms = ["North", "South", "West"]
    room_assigns = sorted(set(itertools.permutations([0, 0, 1, 1, 2, 2])))
    cands = [(s, r) for s in itertools.permutations(range(1, 7)) for r in room_assigns]
    R1 = random.Random(9)
    sol = R1.choice(cands)
    S, Rm = sol

    def mk():
        a, b = R1.sample(range(6), 2)
        t = R1.randrange(9)
        k = R1.randrange(1, 7)
        rr = R1.randrange(3)
        A, B = people[a], people[b]
        if t == 0: return (f"{A} speaks earlier than {B}.", lambda s, r: s[a] < s[b])
        if t == 1: return (f"{A} speaks immediately before {B}.", lambda s, r: s[b] == s[a] + 1)
        if t == 2: return (f"{A} and {B} are in the same room.", lambda s, r: r[a] == r[b])
        if t == 3: return (f"{A} and {B} are in different rooms.", lambda s, r: r[a] != r[b])
        if t == 4: return (f"{A} does not speak in slot {k}.", lambda s, r: s[a] != k)
        if t == 5: return (f"{A} is in the {rooms[rr]} room.", lambda s, r: r[a] == rr)
        if t == 6: return (f"{A} and {B} speak at least three slots apart.", lambda s, r: abs(s[a] - s[b]) >= 3)
        if t == 7: return (f"{A} speaks in an even-numbered slot.", lambda s, r: s[a] % 2 == 0)
        return (f"Whoever speaks in slot {k} is not in the {rooms[rr]} room.",
                lambda s, r: r[s.index(k)] != rr)
    clues, cur = [], cands
    while len(cur) > 1:
        txt, fn = mk()
        if not fn(S, Rm):
            continue
        nxt = [c for c in cur if fn(*c)]
        if len(nxt) < len(cur):
            clues.append((txt, fn))
            cur = nxt
    # prune redundant clues
    i = 0
    while i < len(clues):
        rest = clues[:i] + clues[i + 1:]
        if sum(1 for c in cands if all(f(*c) for _, f in rest)) == 1:
            clues = rest
        else:
            i += 1
    assert [c for c in cands if all(f(*c) for _, f in clues)] == [sol]
    prompt = ("Six speakers (Ana, Ben, Cyd, Dov, Eli, Fay) each get a distinct talk slot 1-6. There are three rooms "
              "(North, South, West) and exactly two speakers are assigned to each room. These facts hold:\n\n"
              + "\n".join(f"{i + 1}. {t}" for i, (t, _) in enumerate(clues)) +
              "\n\nThe solution is unique. Give every speaker's slot and room." +
              json_footer('{"Ana": [<slot>, "<room>"], "Ben": [...], "Cyd": [...], "Dov": [...], "Eli": [...], "Fay": [...]}'))
    exp = {p: [S[i], rooms[Rm[i]]] for i, p in enumerate(people)}
    spec = {"type": "custom", "expected": exp}
    grader = CUSTOM_HEAD + '''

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
'''
    write_task("rsn-01", "reasoning", f"slot/room logic puzzle ({len(clues)} clues)", prompt, spec,
               fence("json", json.dumps(exp)), grader_py=grader, difficulty="hard")


# ---------------------------------------------------------------- rsn-02 weighted tardiness scheduling
def rsn02():
    R2 = random.Random(21)
    jobs = []
    for j in range(8):
        jobs.append({"id": "J" + str(j + 1), "p": R2.randrange(2, 9), "d": R2.randrange(5, 30), "w": R2.randrange(1, 5)})

    def cost(order):
        t = c = 0
        for j in order:
            t += jobs[j]["p"]
            c += jobs[j]["w"] * max(0, t - jobs[j]["d"])
        return c
    best = min(itertools.permutations(range(8)), key=cost)
    opt = cost(best)
    nopt = sum(1 for o in itertools.permutations(range(8)) if cost(o) == opt)
    table = "| job | processing time | due | weight |\n|---|---|---|---|\n" + "\n".join(
        f"| {j['id']} | {j['p']} | {j['d']} | {j['w']} |" for j in jobs)
    prompt = ("One machine must process 8 jobs, one at a time, without idle time or preemption, starting at time 0. "
              "A job finishing at time C with due date d and weight w costs w * max(0, C - d). Find a sequence that "
              "minimises the total cost.\n\n" + table +
              json_footer('{"order": ["J..", ...], "total_cost": <int>}'))
    spec = {"type": "custom", "jobs": jobs, "opt": opt}
    grader = CUSTOM_HEAD + '''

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
'''
    ref = {"order": [jobs[j]["id"] for j in best], "total_cost": opt}
    write_task("rsn-02", "reasoning", f"weighted-tardiness scheduling (opt={opt}, {nopt} optimal orders)", prompt, spec,
               fence("json", json.dumps(ref)), grader_py=grader, difficulty="hard")


# ---------------------------------------------------------------- rsn-03 assignment with side constraint
def rsn03():
    R3 = random.Random(33)
    W = ["Ivo", "Jun", "Kai", "Lea", "Mo", "Nia"]
    T = ["alpha", "beta", "gamma", "delta", "eps", "zeta"]
    cost = [[R3.randrange(3, 30) for _ in T] for _ in W]
    # side constraint: Ivo and Jun must not take adjacent tasks (in listed order)
    def ok(p):
        return abs(p[0] - p[1]) != 1
    def tot(p):
        return sum(cost[i][p[i]] for i in range(6))
    perms = [p for p in itertools.permutations(range(6)) if ok(p)]
    best = min(perms, key=tot)
    opt = tot(best)
    uncon = min(tot(p) for p in itertools.permutations(range(6)))
    tbl = "| | " + " | ".join(T) + " |\n|---|" + "---|" * 6 + "\n" + "\n".join(
        f"| {w} | " + " | ".join(map(str, cost[i])) + " |" for i, w in enumerate(W))
    prompt = ("Assign each of six workers to a different task (one task each). Costs:\n\n" + tbl +
              "\n\nExtra rule: Ivo and Jun must not get tasks that are adjacent in the column order above "
              "(e.g. beta and gamma are adjacent; zeta and alpha are not).\n\n"
              "a) What is the minimum total cost ignoring the extra rule?\nb) Give an optimal assignment obeying the "
              "extra rule and its total cost." +
              json_footer('{"unconstrained_min": <int>, "assignment": {"Ivo": "<task>", ...}, "total_cost": <int>}'))
    spec = {"type": "custom", "cost": cost, "W": W, "T": T, "opt": opt, "uncon": uncon}
    grader = CUSTOM_HEAD + '''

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
'''
    ref = {"unconstrained_min": uncon, "assignment": {W[i]: T[best[i]] for i in range(6)}, "total_cost": opt}
    write_task("rsn-03", "reasoning", "constrained assignment problem", prompt, spec, fence("json", json.dumps(ref)),
               grader_py=grader, difficulty="hard")


# ---------------------------------------------------------------- rsn-04 exact probabilities
def rsn04():
    # a) 4d6 drop lowest >= 15
    a = F(sum(1 for r in itertools.product(range(1, 7), repeat=4) if sum(r) - min(r) >= 15), 6 ** 4)
    # b) 3d8 max-min == 4
    b = F(sum(1 for r in itertools.product(range(1, 9), repeat=3) if max(r) - min(r) == 4), 8 ** 3)
    # c) 5 cards, exactly two suits
    ways = 0
    for k in range(1, 5):  # split 5 cards as k + (5-k) across two chosen suits
        ways += math.comb(13, k) * math.comb(13, 5 - k)
    c = F(math.comb(4, 2) * ways, math.comb(52, 5))
    # d) expected number of d6 rolls until running total >= 10
    E = {}
    for s in range(9, -1, -1):
        E[s] = 1 + sum(E.get(s + k, 0) if s + k < 10 else 0 for k in range(1, 7)) * F(1, 6)
    d = E[0]
    prompt = ("Give exact answers as reduced fractions \"p/q\".\n\n"
              "a) Roll four fair six-sided dice and drop the lowest one. What is the probability the remaining three sum to at least 15?\n"
              "b) Roll three fair eight-sided dice (faces 1-8). What is the probability that the largest minus the smallest equals exactly 4?\n"
              "c) Deal 5 cards from a standard 52-card deck. What is the probability that exactly two suits are represented?\n"
              "d) You repeatedly roll a fair six-sided die and keep a running total. What is the expected number of rolls until the total is at least 10?"
              + json_footer('{"a": "p/q", "b": "p/q", "c": "p/q", "d": "p/q"}'))
    exp = {"a": a, "b": b, "c": c, "d": d}
    spec = {"type": "json", "parts": [{"key": k, "expected": f"{v.numerator}/{v.denominator}", "how": "frac"} for k, v in exp.items()]}
    write_task("rsn-04", "reasoning", "exact probability (4 parts)", prompt, spec,
               fence("json", json.dumps({k: f"{v.numerator}/{v.denominator}" for k, v in exp.items()})), difficulty="medium")


# ---------------------------------------------------------------- rsn-05 counting
def rsn05():
    a = sum(1 for s in itertools.product("abc", repeat=10) if "aa" not in "".join(s) and s.count("b") % 2 == 0)
    blocked = {(2, 2), (4, 1), (5, 4)}
    P = {}
    for x in range(8):
        for y in range(6):
            if (x, y) in blocked:
                P[(x, y)] = 0
            elif x == 0 and y == 0:
                P[(x, y)] = 1
            else:
                P[(x, y)] = P.get((x - 1, y), 0) + P.get((x, y - 1), 0)
    b = P[(7, 5)]
    comp = [1] + [0] * 20
    for n in range(1, 21):
        comp[n] = sum(comp[n - p] for p in (1, 3, 4) if n - p >= 0)
    c = comp[20]
    d = 0
    for mask in range(1 << 15):
        if mask & (mask >> 1):
            continue
        s = sum(i + 1 for i in range(15) if mask >> i & 1)
        if s % 7 == 0:
            d += 1  # includes the empty set
    prompt = ("Give exact integer answers.\n\n"
              "a) How many strings of length 10 over the alphabet {a, b, c} contain no two consecutive a's and an even number of b's?\n"
              "b) How many monotone lattice paths (unit steps right or up) go from (0,0) to (7,5) without passing through any of the points (2,2), (4,1), (5,4)?\n"
              "c) In how many ways can 20 be written as an ordered sum of parts each equal to 1, 3 or 4?\n"
              "d) How many subsets of {1, 2, ..., 15} (including the empty set) contain no two consecutive integers and have a sum divisible by 7?"
              + json_footer('{"a": <int>, "b": <int>, "c": <int>, "d": <int>}'))
    exp = {"a": a, "b": b, "c": c, "d": d}
    spec = {"type": "json", "parts": [{"key": k, "expected": v, "how": "int"} for k, v in exp.items()]}
    write_task("rsn-05", "reasoning", "combinatorial counting (4 parts)", prompt, spec, fence("json", json.dumps(exp)),
               difficulty="hard")


# ---------------------------------------------------------------- rsn-06 trace tricky code
TRACE = '''def weird(a):
    a = list(a)
    i = swaps = 0
    while i < len(a) - 1:
        if a[i] > a[i + 1]:
            a[i], a[i + 1] = a[i + 1], a[i]
            swaps += 1
            i = max(i - 2, 0)
        else:
            i += 2 if a[i] % 2 else 1
    return a, swaps


def chain(n):
    parent = list(range(n))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for i in range(2, n):
        if i % 3 == 0:
            parent[find(i)] = find(i // 3)
        elif i % 2 == 0:
            parent[find(i - 2)] = find(i)
    roots = {find(i) for i in range(n)}
    return len(roots), find(n - 1), parent[:6]
'''


def rsn06():
    ns = {}
    exec(TRACE, ns)
    q = {"q1": ns["weird"]([5, 1, 4, 2, 8, 3]), "q2": ns["weird"]([3, 3, 1, 2, 7, 0, 6]),
         "q3": ns["chain"](12)}
    exp = {"q1_list": q["q1"][0], "q1_swaps": q["q1"][1], "q2_list": q["q2"][0], "q2_swaps": q["q2"][1],
           "q3_roots": q["q3"][0], "q3_find_last": q["q3"][1], "q3_parent_prefix": q["q3"][2]}
    prompt = ("Trace this code by hand (do not guess; the details matter).\n\n" + fence("python", TRACE) +
              "\n\n1. `weird([5, 1, 4, 2, 8, 3])` returns (list, swaps) = ?\n2. `weird([3, 3, 1, 2, 7, 0, 6])` = ?\n"
              "3. `chain(12)` returns (number of roots, find(11), parent[:6]) = ?  (parent[:6] is the list state at the end)"
              + json_footer('{"q1_list": [...], "q1_swaps": <int>, "q2_list": [...], "q2_swaps": <int>, '
                            '"q3_roots": <int>, "q3_find_last": <int>, "q3_parent_prefix": [...]}'))
    parts = []
    for k, v in exp.items():
        parts.append({"key": k, "expected": v, "how": "intlist" if isinstance(v, list) else "int"})
    write_task("rsn-06", "reasoning", "hand-trace tricky loops / union-find", prompt, {"type": "json", "parts": parts},
               fence("json", json.dumps(exp)), difficulty="medium")


# ---------------------------------------------------------------- rsn-07 graph by hand
def rsn07():
    R7 = random.Random(70)
    nodes = list("ABCDEFGHIJ")
    edges = {}
    for i in range(1, 10):
        j = R7.randrange(0, i)
        edges[tuple(sorted((nodes[i], nodes[j])))] = R7.randrange(1, 10)
    while len(edges) < 19:
        a, b = R7.sample(nodes, 2)
        edges.setdefault(tuple(sorted((a, b))), R7.randrange(1, 10))
    adj = {n: [] for n in nodes}
    for (a, b), w in edges.items():
        adj[a].append((b, w)); adj[b].append((a, w))

    def dij(s):
        dist = {s: 0}; cnt = {s: 1}; prev = {}
        pq = [(0, s)]; done = set()
        while pq:
            d, u = heapq.heappop(pq)
            if u in done: continue
            done.add(u)
            for v, w in adj[u]:
                nd = d + w
                if v not in dist or nd < dist[v]:
                    dist[v] = nd; cnt[v] = cnt[u]; prev[v] = u; heapq.heappush(pq, (nd, v))
                elif nd == dist[v]:
                    cnt[v] += cnt[u]
        return dist, cnt, prev
    dist, cnt, prev = dij("A")
    # MST weight (Kruskal)
    par = {n: n for n in nodes}
    def f(x):
        while par[x] != x: x = par[x]
        return x
    mst = 0
    for (a, b), w in sorted(edges.items(), key=lambda e: e[1]):
        if f(a) != f(b): par[f(a)] = f(b); mst += w
    far = max(nodes, key=lambda n: (dist[n], n))
    within = sorted(n for n in nodes if dist[n] <= 8)
    multi = sorted(n for n in nodes if cnt[n] > 1)
    elist = ", ".join(f"{a}-{b}:{w}" for (a, b), w in sorted(edges.items()))
    prompt = ("Undirected weighted graph (edge: weight):\n\n" + elist +
              "\n\nAnswer:\n1. shortest distance from A to J\n2. the vertex farthest from A by shortest-path distance "
              "(if tied, the alphabetically last one) and its distance\n3. the set of vertices whose distance from A is at most 8 (including A)\n"
              "4. the set of vertices that have more than one distinct shortest path from A\n5. total weight of a minimum spanning tree"
              + json_footer('{"dist_AJ": <int>, "farthest": "<vertex>", "farthest_dist": <int>, "within8": [...], '
                            '"multi_shortest": [...], "mst_weight": <int>}'))
    exp = {"dist_AJ": dist["J"], "farthest": far, "farthest_dist": dist[far], "within8": within, "multi_shortest": multi,
           "mst_weight": mst}
    spec = {"type": "json", "parts": [
        {"key": "dist_AJ", "expected": dist["J"], "how": "int"},
        {"key": "farthest", "expected": far, "how": "str"},
        {"key": "farthest_dist", "expected": dist[far], "how": "int"},
        {"key": "within8", "expected": within, "how": "set"},
        {"key": "multi_shortest", "expected": multi, "how": "set"},
        {"key": "mst_weight", "expected": mst, "how": "int"}]}
    write_task("rsn-07", "reasoning", "graph search by hand", prompt, spec, fence("json", json.dumps(exp)), difficulty="medium")


# ---------------------------------------------------------------- rsn-08 log root cause
LOG = """2026-03-14T10:00:02.114Z cache-svc   WARN  eviction rate high: 412 keys/s (threshold 400)
2026-03-14T10:00:05.870Z api-gw      INFO  p99=212ms rps=1840
2026-03-14T10:00:31.002Z auth-svc    WARN  TLS certificate for auth.internal expires in 29 days
2026-03-14T10:01:05.871Z api-gw      INFO  p99=219ms rps=1856
2026-03-14T10:01:40.554Z cache-svc   WARN  eviction rate high: 431 keys/s (threshold 400)
2026-03-14T10:02:11.309Z config-agent INFO  applied bundle r1187 to orders-svc (changed: db.pool.max 50->5, http.timeout 30s->30s, log.level info->info)
2026-03-14T10:02:11.950Z orders-svc  INFO  hot-reload complete, bundle r1187
2026-03-14T10:02:44.020Z orders-svc  WARN  db pool exhausted, waiting for connection (active=5 idle=0 waiters=3)
2026-03-14T10:02:49.300Z inventory-svc GC   pause 1.8s (old gen 91%)
2026-03-14T10:03:05.873Z api-gw      INFO  p99=611ms rps=1849
2026-03-14T10:03:12.145Z orders-svc  ERROR acquire connection timed out after 2000ms (waiters=41)
2026-03-14T10:03:12.990Z api-gw      WARN  upstream orders-svc 504 on POST /v1/orders (2031ms)
2026-03-14T10:03:13.402Z auth-svc    WARN  token introspection slow: 380ms
2026-03-14T10:03:20.118Z orders-svc  ERROR acquire connection timed out after 2000ms (waiters=77)
2026-03-14T10:03:31.660Z api-gw      ERROR circuit breaker OPEN for orders-svc (error rate 38%)
2026-03-14T10:03:32.004Z inventory-svc WARN reservation callback from orders-svc missing for 12 orders
2026-03-14T10:03:40.551Z cache-svc   WARN  eviction rate high: 428 keys/s (threshold 400)
2026-03-14T10:03:58.230Z db-primary  INFO  connections: 61/400 in use, cpu 22%
2026-03-14T10:04:05.874Z api-gw      INFO  p99=2410ms rps=1210
2026-03-14T10:04:31.661Z api-gw      INFO  circuit breaker HALF-OPEN for orders-svc
2026-03-14T10:04:33.902Z orders-svc  ERROR acquire connection timed out after 2000ms (waiters=19)
2026-03-14T10:04:33.903Z api-gw      ERROR circuit breaker OPEN for orders-svc (probe failed)
2026-03-14T10:05:02.007Z inventory-svc GC   pause 0.4s (old gen 64%)
2026-03-14T10:05:05.875Z api-gw      INFO  p99=2380ms rps=1190"""


def rsn08():
    prompt = ("Here is an excerpt of aggregated production logs around an incident:\n\n" + fence("text", LOG) +
              "\n\nAnswer:\n"
              "1. `root_cause`: A) cache-svc evictions overloading the database  B) the configuration bundle r1187 shrinking "
              "the orders-svc DB connection pool  C) inventory-svc GC pauses delaying order reservations  D) db-primary running out "
              "of connections  E) the expiring auth certificate\n"
              "2. `first_symptom`: timestamp (exactly as printed) of the first log line that shows the root cause starting to hurt "
              "orders-svc itself\n"
              "3. `first_user_error`: timestamp of the first line showing a failed client request\n"
              "4. `db_primary_saturated`: true/false - does the log show the database server itself was saturated?\n"
              "5. `cache_related`: true/false - is the cache eviction warning part of this incident's causal chain?\n"
              "6. `fix`: A) restart inventory-svc  B) raise db-primary max_connections  C) roll back/correct db.pool.max for orders-svc "
              "D) increase api-gw circuit breaker threshold  E) flush cache-svc\n"
              "7. `breaker_opens`: how many times did the circuit breaker transition to OPEN in this excerpt?"
              + json_footer('{"root_cause": "<letter>", "first_symptom": "<timestamp>", "first_user_error": "<timestamp>", '
                            '"db_primary_saturated": <bool>, "cache_related": <bool>, "fix": "<letter>", "breaker_opens": <int>}'))
    exp = {"root_cause": "B", "first_symptom": "2026-03-14T10:02:44.020Z", "first_user_error": "2026-03-14T10:03:12.990Z",
           "db_primary_saturated": False, "cache_related": False, "fix": "C", "breaker_opens": 2}
    spec = {"type": "json", "parts": [{"key": k, "expected": v, "how": "int" if k == "breaker_opens" else "str"} for k, v in exp.items()]}
    write_task("rsn-08", "reasoning", "incident log root-cause analysis", prompt, spec, fence("json", json.dumps(exp)),
               difficulty="easy")


# ---------------------------------------------------------------- rsn-09 estimation with tolerances
def rsn09():
    a = len(str(math.factorial(500)))
    n = 10 ** 6
    b = math.fsum(1 / math.sqrt(k) for k in range(1, n + 1))
    c = next(k for k in range(1, 200) if math.factorial(k) > 10 ** 100)
    p = 1.0
    for i in range(40):
        p *= (365 - i) / 365
    d = 1 - p
    N = 10 ** 6
    mu = [1] * (N + 1)
    sq = [True] * (N + 1)
    for q in range(2, int(N ** 0.5) + 1):
        for m in range(q * q, N + 1, q * q):
            sq[m] = False
    e = sum(1 for k in range(1, N + 1) if sq[k])
    prompt = ("Estimate (no code execution is available). Each answer is scored against a tolerance given in brackets.\n\n"
              "a) the number of decimal digits of 500!  [exact]\n"
              "b) sum_{k=1}^{1,000,000} 1/sqrt(k)  [absolute error <= 0.01]\n"
              "c) the smallest n with n! > 10^100  [exact]\n"
              "d) probability that among 40 people with uniformly random birthdays (365 days) at least two share one  [abs error <= 0.002]\n"
              "e) how many integers in 1..1,000,000 are squarefree  [relative error <= 0.05%]"
              + json_footer('{"a": <int>, "b": <number>, "c": <int>, "d": <number>, "e": <int>}'))
    spec = {"type": "json", "parts": [
        {"key": "a", "expected": a, "how": "int"},
        {"key": "b", "expected": b, "how": "num", "tol": 0.01 / b},
        {"key": "c", "expected": c, "how": "int"},
        {"key": "d", "expected": d, "how": "num", "tol": 0.002},
        {"key": "e", "expected": e, "how": "num", "tol": 0.0005}]}
    write_task("rsn-09", "reasoning", "estimation with tolerances", prompt, spec,
               fence("json", json.dumps({"a": a, "b": round(b, 4), "c": c, "d": round(d, 4), "e": e})), difficulty="hard")


# ---------------------------------------------------------------- rsn-10 Markov chain exact
def solve_linear(A, bvec):
    n = len(A)
    M = [row[:] + [bvec[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c] / M[c][c]
                M[r] = [x - f * y for x, y in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def rsn10():
    # states 0..6; 0 and 6 absorbing. From s: +1 w.p. 2/5, -1 w.p. 2/5, stay 1/5; except state 3: stay prob replaced by jump to 0.
    def trans(s):
        t = {s + 1: F(2, 5), s - 1: F(2, 5)}
        if s == 3:
            t[0] = t.get(0, 0) + F(1, 5)
        else:
            t[s] = t.get(s, 0) + F(1, 5)
        return t
    inner = [1, 2, 3, 4, 5]
    idx = {s: i for i, s in enumerate(inner)}
    def system(rhs_fn, absorb_val):
        A = [[F(0)] * 5 for _ in inner]
        b = [F(0)] * 5
        for s in inner:
            A[idx[s]][idx[s]] += 1
            b[idx[s]] += rhs_fn
            for t, p in trans(s).items():
                if t in idx:
                    A[idx[s]][idx[t]] -= p
                else:
                    b[idx[s]] += p * absorb_val(t)
        return solve_linear(A, b)
    win = system(F(0), lambda t: F(1) if t == 6 else F(0))
    steps = system(F(1), lambda t: F(0))
    pw, es = win[idx[2]], steps[idx[2]]
    p5 = win[idx[5]]
    prompt = ("A token moves on positions 0..6. Positions 0 and 6 end the game. From any position 1-5, each step it moves +1 "
              "with probability 2/5, -1 with probability 2/5, and otherwise (probability 1/5) stays put - except at position 3, "
              "where that 1/5 instead sends it straight to position 0 (a trapdoor).\n\nStarting at position 2:\n"
              "a) the probability of ending at 6\nb) the expected number of steps until the game ends\n"
              "c) also: starting at position 5, the probability of ending at 6\n\nGive exact reduced fractions."
              + json_footer('{"p_win_from2": "p/q", "expected_steps_from2": "p/q", "p_win_from5": "p/q"}'))
    exp = {"p_win_from2": pw, "expected_steps_from2": es, "p_win_from5": p5}
    spec = {"type": "json", "parts": [{"key": k, "expected": f"{v.numerator}/{v.denominator}", "how": "frac"} for k, v in exp.items()]}
    write_task("rsn-10", "reasoning", "absorbing Markov chain, exact", prompt, spec,
               fence("json", json.dumps({k: f"{v.numerator}/{v.denominator}" for k, v in exp.items()})), difficulty="hard")


# ---------------------------------------------------------------- rsn-11 combinatorial game
def rsn11():
    G = {0: 0}
    for n in range(1, 30):
        opts = set()
        for m in (1, 3, 4):
            if n - m >= 0:
                opts.add(G[n - m])
        for a in range(1, n):
            b = n - a
            if a < b:
                opts.add(G[a] ^ G[b])
        g = 0
        while g in opts: g += 1
        G[n] = g
    def win(piles):
        x = 0
        for p in piles: x ^= G[p]
        return "first" if x else "second"
    qs = {"p7": [7], "p10": [10], "p5_6": [5, 6], "p8_9_11": [8, 9, 11], "p2_2_13": [2, 2, 13]}
    prompt = ("Game: there are piles of stones. Players alternate; on a turn a player either removes 1, 3 or 4 stones from "
              "one pile, or splits one pile into two non-empty piles of DIFFERENT sizes. A player who cannot move loses.\n\n"
              "For each starting position, who wins with perfect play (\"first\" or \"second\" player)?\n"
              + "\n".join(f"- `{k}`: piles {v}" for k, v in qs.items()) +
              "\n\nAlso give the Sprague-Grundy value of a single pile of 12." +
              json_footer('{"p7": "first|second", "p10": "...", "p5_6": "...", "p8_9_11": "...", "p2_2_13": "...", "grundy12": <int>}'))
    exp = {k: win(v) for k, v in qs.items()}
    exp["grundy12"] = G[12]
    spec = {"type": "json", "parts": [{"key": k, "expected": v, "how": "int" if k == "grundy12" else "str"} for k, v in exp.items()]}
    write_task("rsn-11", "reasoning", "impartial game / Grundy values", prompt, spec, fence("json", json.dumps(exp)),
               difficulty="hard")


# ---------------------------------------------------------------- rsn-12 knights and knaves
def rsn12():
    P = list("ABCDEF")
    R12 = random.Random(1212)
    def gen_stmt(i):
        t = R12.randrange(6)
        others = [j for j in range(6) if j != i]
        a, b = R12.sample(others, 2)
        k = R12.randrange(1, 5)
        if t == 0: return (f"{P[a]} is a knave.", lambda w: not w[a])
        if t == 1: return (f"{P[a]} and {P[b]} are of the same type.", lambda w: w[a] == w[b])
        if t == 2: return (f"Exactly {k} of the six of us are knights.", lambda w: sum(w) == k)
        if t == 3: return (f"If {P[a]} is a knight, then {P[b]} is a knave.", lambda w: (not w[a]) or (not w[b]))
        if t == 4: return (f"At least one of {P[a]} and {P[b]} is a knave.", lambda w: (not w[a]) or (not w[b]) or False)
        return (f"{P[a]} is a knight or {P[b]} is a knight, but not both.", lambda w: w[a] != w[b])
    for _ in range(10000):
        stmts = [gen_stmt(i) for i in range(6)]
        sols = [w for w in itertools.product([True, False], repeat=6)
                if all(stmts[i][1](w) == w[i] for i in range(6))]
        if len(sols) == 1 and 2 <= sum(sols[0]) <= 4:
            break
    sol = sols[0]
    prompt = ("On an island, knights always tell the truth and knaves always lie. Six inhabitants A-F each make one statement:\n\n"
              + "\n".join(f"- {P[i]}: \"{stmts[i][0]}\"" for i in range(6)) +
              "\n\nDetermine each person's type (the solution is unique)."
              + json_footer('{"A": "knight|knave", "B": "...", "C": "...", "D": "...", "E": "...", "F": "..."}'))
    exp = {P[i]: "knight" if sol[i] else "knave" for i in range(6)}
    spec = {"type": "json", "parts": [{"key": k, "expected": v, "how": "str"} for k, v in exp.items()]}
    write_task("rsn-12", "reasoning", "knights and knaves (6 people)", prompt, spec, fence("json", json.dumps(exp)),
               difficulty="medium")


# ---------------------------------------------------------------- rsn-13 intervals
def rsn13():
    R13 = random.Random(1313)
    iv = []
    for i in range(14):
        s = R13.randrange(0, 90)
        iv.append((s, s + R13.randrange(3, 25)))
    iv.sort()
    # half-open [s, e)
    ev = sorted([(s, 1) for s, e in iv] + [(e, -1) for s, e in iv], key=lambda x: (x[0], x[1]))
    cur = best = 0
    for t, d in ev:
        cur += d; best = max(best, cur)
    rooms = best
    # max non-overlapping (half-open)
    cnt, end = 0, -1
    for s, e in sorted(iv, key=lambda x: x[1]):
        if s >= end: cnt += 1; end = e
    pts = sorted(set([s for s, _ in iv] + [e for _, e in iv]))
    union = cov3 = 0
    for a, b in zip(pts, pts[1:]):
        c = sum(1 for s, e in iv if s <= a and b <= e)
        if c >= 1: union += b - a
        if c >= 3: cov3 += b - a
    # largest gap inside [min start, max end] not covered
    gap = 0
    for a, b in zip(pts, pts[1:]):
        if sum(1 for s, e in iv if s <= a and b <= e) == 0: gap = max(gap, b - a)
    prompt = ("Meetings as half-open intervals [start, end) in minutes:\n\n" + ", ".join(f"[{s}, {e})" for s, e in iv) +
              "\n\nCompute:\n1. the minimum number of rooms needed to host all meetings\n2. the maximum number of pairwise "
              "non-overlapping meetings\n3. the total length of time covered by at least one meeting\n4. the total length of "
              "time covered by at least three meetings simultaneously\n5. the length of the longest gap between the first start "
              "and the last end during which no meeting runs (0 if none)"
              + json_footer('{"rooms": <int>, "max_disjoint": <int>, "union_len": <int>, "cov3_len": <int>, "longest_gap": <int>}'))
    exp = {"rooms": rooms, "max_disjoint": cnt, "union_len": union, "cov3_len": cov3, "longest_gap": gap}
    spec = {"type": "json", "parts": [{"key": k, "expected": v, "how": "int"} for k, v in exp.items()]}
    write_task("rsn-13", "reasoning", "interval sweep by hand", prompt, spec, fence("json", json.dumps(exp)), difficulty="medium")


# ---------------------------------------------------------------- rsn-14 cryptarithm
def solve_crypt(a, b, c):
    letters = sorted(set(a + b + c))
    if len(letters) > 10: return []
    lead = {w[0] for w in (a, b, c)}
    sols = []
    A, B, Cw = a[::-1], b[::-1], c[::-1]
    L = len(Cw)
    order = []
    for i in range(L):
        for w in (A, B, Cw):
            if i < len(w) and w[i] not in order: order.append(w[i])
    # simple backtracking by full assignment with column check
    def val(w, m): return int("".join(str(m[ch]) for ch in w))
    def rec(k, m, used):
        if k == len(order):
            if val(a, m) + val(b, m) == val(c, m): sols.append(dict(m))
            return
        ch = order[k]
        for d in range(10):
            if d in used or (d == 0 and ch in lead): continue
            m[ch] = d
            # partial column check: once all letters of the lowest j columns are assigned
            ok = True
            j = 0
            carry = 0
            while j < L:
                cols = [w[j] for w in (A, B) if j < len(w)]
                if any(x not in m for x in cols + [Cw[j]]): break
                s = sum(m[x] for x in cols) + carry
                if s % 10 != m[Cw[j]]: ok = False; break
                carry = s // 10
                j += 1
            if ok: rec(k + 1, m, used | {d})
            del m[ch]
            if len(sols) > 1: return
    rec(0, {}, frozenset())
    return sols


def rsn14():
    words = ["LOOP", "TRACE", "SPEED", "TOKEN", "GRAPH", "STACK", "CACHE", "PROBE", "SHARD", "NODES", "QUEUE", "BATCH",
             "MODEL", "LAYER", "STEPS", "HEAP", "TREE", "PATH", "LOAD", "CORE", "BYTE", "LINK", "PORT", "FLAG", "MASK"]
    for x in words:
        for y in words:
            if x >= y: continue
            for z in words + ["ROUTER", "THREAD", "SERVER", "KERNEL", "BUFFER", "VECTOR", "SCHEMA", "LOOPS", "STREAM", "MEMORY"]:
                if z in (x, y) or len(z) < max(len(x), len(y)): continue
                if len(set(x + y + z)) < 8: continue
                s = solve_crypt(x, y, z)
                if len(s) == 1:
                    sol = s[0]
                    prompt = (f"Solve the cryptarithm  {x} + {y} = {z}\n\nEach letter stands for a different decimal digit, "
                              "and no number has a leading zero. The solution is unique. Give the digit of every letter."
                              + json_footer('{' + ", ".join(f'"{ch}": <digit>' for ch in sorted(sol)) + '}'))
                    spec = {"type": "json", "parts": [{"key": ch, "expected": d, "how": "int"} for ch, d in sorted(sol.items())]}
                    write_task("rsn-14", "reasoning", f"cryptarithm {x}+{y}={z}", prompt, spec,
                               fence("json", json.dumps(dict(sorted(sol.items())))), difficulty="medium")
                    return
    raise SystemExit("no cryptarithm found")


# ---------------------------------------------------------------- rsn-15 DP by hand
def rsn15():
    s1, s2 = "PARALLELISM", "PARABOLIC"
    D = [[0] * (len(s2) + 1) for _ in range(len(s1) + 1)]
    for i in range(len(s1) + 1):
        for j in range(len(s2) + 1):
            if i == 0 or j == 0: D[i][j] = i + j
            else: D[i][j] = min(D[i - 1][j] + 1, D[i][j - 1] + 1, D[i - 1][j - 1] + (s1[i - 1] != s2[j - 1]))
    ed = D[-1][-1]
    a, b = "TRANSFORMER", "RECURRENT"
    L = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            L[i][j] = L[i - 1][j - 1] + 1 if a[i - 1] == b[j - 1] else max(L[i - 1][j], L[i][j - 1])
    lcs = L[-1][-1]
    seq = [4, 9, 2, 7, 3, 8, 1, 6, 5, 10, 3, 11]
    n = len(seq)
    ln = [1] * n; ct = [1] * n
    for i in range(n):
        for j in range(i):
            if seq[j] < seq[i]:
                if ln[j] + 1 > ln[i]: ln[i], ct[i] = ln[j] + 1, ct[j]
                elif ln[j] + 1 == ln[i]: ct[i] += ct[j]
    lis = max(ln)
    nlis = sum(c for l, c in zip(ln, ct) if l == lis)
    coins, target = [1, 5, 12, 19], 47
    INF = 10 ** 9
    mc = [0] + [INF] * target
    for v in range(1, target + 1):
        mc[v] = min(mc[v - c] + 1 for c in coins if c <= v)
    ways = [1] + [0] * target
    for c in coins:
        for v in range(c, target + 1): ways[v] += ways[v - c]
    greedy, v = 0, target
    for c in sorted(coins, reverse=True):
        greedy += v // c; v %= c
    prompt = ("Compute by hand (dynamic programming welcome):\n\n"
              f"1. `edit`: Levenshtein distance (unit insert/delete/substitute) between {s1} and {s2}\n"
              f"2. `lcs`: length of the longest common subsequence of {a} and {b}\n"
              f"3. `lis` and `n_lis`: length of the longest strictly increasing subsequence of {seq}, and the number of "
              "such subsequences of that maximum length (counted by index positions)\n"
              f"4. `min_coins`: fewest coins from denominations {coins} (unlimited supply) summing to {target}; `greedy_coins`: "
              "how many coins the largest-first greedy method uses; `ways`: number of distinct multisets of coins summing to "
              f"{target}" + json_footer('{"edit": <int>, "lcs": <int>, "lis": <int>, "n_lis": <int>, "min_coins": <int>, '
                                        '"greedy_coins": <int>, "ways": <int>}'))
    exp = {"edit": ed, "lcs": lcs, "lis": lis, "n_lis": nlis, "min_coins": mc[target], "greedy_coins": greedy,
           "ways": ways[target]}
    spec = {"type": "json", "parts": [{"key": k, "expected": v, "how": "int"} for k, v in exp.items()]}
    write_task("rsn-15", "reasoning", "DP by hand (edit/LCS/LIS/coins)", prompt, spec, fence("json", json.dumps(exp)),
               difficulty="medium")


if __name__ == "__main__":
    for fn in [rsn01, rsn02, rsn03, rsn04, rsn05, rsn06, rsn07, rsn08, rsn09, rsn10, rsn11, rsn12, rsn13, rsn14, rsn15]:
        fn()
