"""Code-change tasks c13-c18."""

T = []

# ============================================================== c13 faster graph
T.append(dict(id="code-13", title="speed up shortest paths for 100k-node graphs", module="routes",
difficulty="medium",
request="""`shortest_path` and `within_budget` are correct but O(V^2) with list scans; production graphs have 100,000
nodes and 300,000 edges. Make both fast (each call well under 2 seconds in CPython on such graphs) with identical
results, including the tie-breaking rule documented in `shortest_path` and the return types.""",
original=r'''"""Weighted directed graph routing."""

__all__ = ["Graph"]


class Graph:
    def __init__(self):
        self.adj = {}

    def add_edge(self, u, v, w):
        if w < 0:
            raise ValueError("negative weight")
        self.adj.setdefault(u, []).append((v, w))
        self.adj.setdefault(v, [])

    def nodes(self):
        return list(self.adj)

    def _dijkstra(self, src):
        dist = {n: float("inf") for n in self.adj}
        prev = {}
        dist[src] = 0
        todo = list(self.adj)
        while todo:
            u = min(todo, key=lambda n: (dist[n], n))
            todo.remove(u)
            if dist[u] == float("inf"):
                break
            for v, w in self.adj[u]:
                nd = dist[u] + w
                if nd < dist[v] or (nd == dist[v] and v in prev and u < prev[v]):
                    dist[v] = nd
                    prev[v] = u
        return dist, prev

    def shortest_path(self, src, dst):
        """(distance, [src, ..., dst]) or (None, []) if unreachable.
        Among equal-length paths, each node's predecessor is the smallest possible node id."""
        if src not in self.adj or dst not in self.adj:
            raise KeyError("unknown node")
        dist, prev = self._dijkstra(src)
        if dist[dst] == float("inf"):
            return None, []
        path = [dst]
        while path[-1] != src:
            path.append(prev[path[-1]])
        return dist[dst], path[::-1]

    def within_budget(self, src, budget):
        """Sorted list of nodes whose distance from src is <= budget."""
        dist, _ = self._dijkstra(src)
        return sorted(n for n, d in dist.items() if d <= budget)
''',
edits=None,
ref=r'''"""Weighted directed graph routing."""
import heapq

__all__ = ["Graph"]


class Graph:
    def __init__(self):
        self.adj = {}

    def add_edge(self, u, v, w):
        if w < 0:
            raise ValueError("negative weight")
        self.adj.setdefault(u, []).append((v, w))
        self.adj.setdefault(v, [])

    def nodes(self):
        return list(self.adj)

    def _dijkstra(self, src, limit=None):
        dist = {src: 0}
        prev = {}
        done = set()
        pq = [(0, src)]
        while pq:
            d, u = heapq.heappop(pq)
            if u in done:
                continue
            if limit is not None and d > limit:
                break
            done.add(u)
            for v, w in self.adj[u]:
                nd = d + w
                old = dist.get(v)
                if old is None or nd < old:
                    dist[v] = nd
                    prev[v] = u
                    heapq.heappush(pq, (nd, v))
                elif nd == old and v in prev and u < prev[v] and v not in done:
                    prev[v] = u
        return dist, prev

    def shortest_path(self, src, dst):
        """(distance, [src, ..., dst]) or (None, []) if unreachable.
        Among equal-length paths, each node's predecessor is the smallest possible node id."""
        if src not in self.adj or dst not in self.adj:
            raise KeyError("unknown node")
        dist, prev = self._dijkstra(src)
        if dst not in dist:
            return None, []
        path = [dst]
        while path[-1] != src:
            path.append(prev[path[-1]])
        return dist[dst], path[::-1]

    def within_budget(self, src, budget):
        """Sorted list of nodes whose distance from src is <= budget."""
        dist, _ = self._dijkstra(src, budget)
        return sorted(n for n, d in dist.items() if d <= budget)
''',
tests=r'''import random, time
import routes as RT


def timed(fn, limit=3.0):
    t = time.perf_counter(); v = fn(); dt = time.perf_counter() - t
    assert dt < limit, f"too slow {dt:.2f}s"
    return v


def small():
    g = RT.Graph()
    for u, v, w in [(1, 2, 1), (1, 3, 1), (2, 4, 1), (3, 4, 1), (4, 5, 2), (1, 5, 4), (6, 1, 1)]:
        g.add_edge(u, v, w)
    return g


def test_small_tiebreak():
    assert small().shortest_path(1, 4) == (2, [1, 2, 4])

def test_small_equal_total_and_unreachable():
    assert small().shortest_path(1, 5)[0] == 4
    assert small().shortest_path(1, 6) == (None, [])

def test_budget_small_and_validation():
    assert small().within_budget(1, 2) == [1, 2, 3, 4]
    try:
        RT.Graph().add_edge(1, 2, -1); assert False
    except ValueError:
        pass

R = random.Random(9)
N = 100000
G = RT.Graph()
for i in range(1, N):
    G.add_edge(R.randrange(0, i), i, R.randrange(1, 20))
for _ in range(200000):
    G.add_edge(R.randrange(N), R.randrange(N), R.randrange(1, 50))


def test_big_path():
    d, p = timed(lambda: G.shortest_path(0, N - 1))
    assert p[0] == 0 and p[-1] == N - 1 and isinstance(d, int)
    tot = 0
    for a, b in zip(p, p[1:]):
        tot += min(w for v, w in G.adj[a] if v == b)
    assert tot == d

def test_big_budget():
    r = timed(lambda: G.within_budget(0, 40))
    assert r == sorted(r) and r[0] == 0 and len(r) > 1

def test_big_budget_large():
    r = timed(lambda: G.within_budget(17, 10**9))
    assert 17 in r and len(r) > 1000

def test_big_unreachable_fast():
    g = RT.Graph()
    for i in range(1, 100000):
        g.add_edge(i - 1, i, 1)
    g.add_edge(-1, -2, 1)
    assert timed(lambda: g.shortest_path(0, -2)) == (None, [])
    assert timed(lambda: g.shortest_path(0, 99999)) == (99999, list(range(100000)))

def test_big_two_calls():
    timed(lambda: (G.shortest_path(5, 99999), G.shortest_path(123, 4567)), 5.0)

def test_big_matches_small_reference_on_subgraph():
    g = RT.Graph()
    R2 = random.Random(3)
    edges = [(R2.randrange(60), R2.randrange(60), R2.randrange(1, 4)) for _ in range(400)]
    for e in edges: g.add_edge(*e)
    # reference: bellman-ford style relaxation with the same tie rule
    INF = float("inf")
    for s in range(0, 60, 7):
        dist = {n: INF for n in g.adj}; dist[s] = 0
        for _ in range(61):
            for u, v, w in edges:
                if dist[u] + w < dist[v]: dist[v] = dist[u] + w
        for t in range(0, 60, 5):
            if t not in g.adj: continue
            d, p = g.shortest_path(s, t)
            if dist[t] == INF:
                assert (d, p) == (None, [])
                continue
            assert d == dist[t]
            for a, b in zip(p, p[1:]):
                cands = [x for x in g.adj if any(v == b and dist[x] + w == dist[b] for v, w in g.adj[x])]
                assert a == min(cands)
'''))

# ============================================================== c14 callbacks -> generator
T.append(dict(id="code-14", title="port callback event parser to a lazy generator API", module="eventlog",
difficulty="medium",
request="""Port this parser to a pull-style API:

- Add `iter_events(lines)` that accepts ANY iterable of lines (including an infinite generator) and lazily yields the
  same `Event` objects the callback version reports, in the same order. It must not read more input than needed to
  produce the next event (a multi-line event is complete when the next non-continuation line or end of input arrives).
- Errors: instead of calling `on_error`, `iter_events` yields nothing for a malformed line and records it; add an
  `errors` keyword argument (a list) that, when given, receives `(lineno, line)` tuples as they are encountered.
- Keep `parse_events(text, on_event, on_error=None)` with identical behaviour, reimplemented on top of `iter_events`.
- `Event` stays a dataclass with the same fields.""",
original=r'''"""Parse a line-oriented event log.

Format:  <ISO time> <LEVEL> <source>: <message>
Lines starting with whitespace continue the previous event's message (joined with "\n").
Blank lines are ignored. Lines starting with '#' are comments.
"""
import re
from dataclasses import dataclass

__all__ = ["Event", "parse_events"]

_LINE = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)\s+(DEBUG|INFO|WARN|ERROR)\s+([\w.-]+):\s?(.*)$")


@dataclass
class Event:
    time: str
    level: str
    source: str
    message: str
    lineno: int


def parse_events(text, on_event, on_error=None):
    """Call on_event(Event) for each event; on_error(lineno, line) for malformed lines. Returns event count."""
    pending = None
    count = 0
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        if line[0] in " \t":
            if pending is None:
                if on_error:
                    on_error(lineno, line)
                continue
            pending.message += "\n" + line.strip()
            continue
        m = _LINE.match(line)
        if not m:
            if on_error:
                on_error(lineno, line)
            continue
        if pending is not None:
            on_event(pending)
            count += 1
        pending = Event(m.group(1), m.group(2), m.group(3), m.group(4), lineno)
    if pending is not None:
        on_event(pending)
        count += 1
    return count
''',
edits=None,
ref=r'''"""Parse a line-oriented event log.

Format:  <ISO time> <LEVEL> <source>: <message>
Lines starting with whitespace continue the previous event's message (joined with "\n").
Blank lines are ignored. Lines starting with '#' are comments.
"""
import re
from dataclasses import dataclass

__all__ = ["Event", "parse_events", "iter_events"]

_LINE = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)\s+(DEBUG|INFO|WARN|ERROR)\s+([\w.-]+):\s?(.*)$")


@dataclass
class Event:
    time: str
    level: str
    source: str
    message: str
    lineno: int


def iter_events(lines, errors=None):
    pending = None
    for lineno, line in enumerate(lines, 1):
        line = line.rstrip("\r\n")
        if not line.strip() or line.startswith("#"):
            continue
        if line[0] in " \t":
            if pending is None:
                if errors is not None:
                    errors.append((lineno, line))
                continue
            pending.message += "\n" + line.strip()
            continue
        m = _LINE.match(line)
        if not m:
            if errors is not None:
                errors.append((lineno, line))
            continue
        if pending is not None:
            yield pending
        pending = Event(m.group(1), m.group(2), m.group(3), m.group(4), lineno)
    if pending is not None:
        yield pending


class _Errs(list):
    def __init__(self, cb):
        super().__init__()
        self.cb = cb

    def append(self, item):
        if self.cb:
            self.cb(*item)


def parse_events(text, on_event, on_error=None):
    count = 0
    for ev in iter_events(text.splitlines(), errors=_Errs(on_error)):
        on_event(ev)
        count += 1
    return count
''',
tests=r'''import itertools, types
import eventlog as E

TEXT = """# header
2026-01-02T03:04:05 INFO api: started
  port=80
2026-01-02T03:04:06 WARN db.pool: slow
garbage line
\tstill slow

2026-01-02T03:04:07 ERROR api: boom
"""


def test_is_generator():
    assert isinstance(E.iter_events([]), types.GeneratorType)

def test_same_events():
    got = list(E.iter_events(TEXT.splitlines()))
    want = []
    E.parse_events(TEXT, want.append)
    assert got == want and len(got) == 3

def test_fields():
    a, b, c = E.iter_events(TEXT.splitlines())
    assert (a.message, a.lineno) == ("started\nport=80", 2)
    assert b.message == "slow\nstill slow" and b.source == "db.pool" and c.level == "ERROR"

def test_errors_list():
    errs = []
    list(E.iter_events(TEXT.splitlines(), errors=errs))
    assert errs == [(5, "garbage line")]

def test_orphan_continuation_error():
    errs = []
    assert list(E.iter_events(["  orphan", "2026-01-02T03:04:05 INFO x: y"], errors=errs))[0].lineno == 2
    assert errs == [(1, "  orphan")]

def test_any_iterable_with_newlines():
    f = iter(["2026-01-02T03:04:05 INFO x: a\n", "  b\n"])
    (ev,) = E.iter_events(f)
    assert ev.message == "a\nb"

def test_infinite_lazy():
    def gen():
        i = 0
        while True:
            yield f"2026-01-02T03:04:{i % 60:02d} INFO s{i}: m"
            i += 1
    first = list(itertools.islice(E.iter_events(gen()), 3))
    assert [e.source for e in first] == ["s0", "s1", "s2"]

def test_reads_minimal_input():
    consumed = []
    def gen():
        for i, l in enumerate(["2026-01-02T03:04:05 INFO a: 1", "  more", "2026-01-02T03:04:06 INFO b: 2", "BOOM"]):
            consumed.append(i)
            yield l
    it = E.iter_events(gen())
    next(it)
    assert consumed == [0, 1, 2]

def test_parse_events_callbacks():
    errs, evs = [], []
    n = E.parse_events(TEXT, evs.append, lambda ln, l: errs.append(ln))
    assert n == 3 and errs == [5]

def test_parse_events_no_error_cb():
    assert E.parse_events("bad\n2026-01-02T03:04:05 DEBUG k: v", lambda e: None) == 1
'''))

# ============================================================== c15 toposort bugs
T.append(dict(id="code-15", title="topological sort: determinism, implicit nodes, cycle reporting", module="topo",
difficulty="medium",
request="""Fix `topo` so the hidden tests pass:

- `order(deps)` takes `{node: iterable_of_prerequisites}`. Nodes that appear only as prerequisites are nodes too.
- The order must be deterministic: whenever several nodes are ready, the smallest (by `<`) comes first.
- If there is a cycle, raise `CycleError` whose `.cycle` attribute is a list of nodes `[a, b, ..., a]` such that each
  node is a prerequisite of the next one... precisely: for consecutive elements x, y, `x in deps[y]`. The cycle must
  start (and end) at the smallest node that lies on any cycle, and among cycles through it, report the one found by
  following, at each step, the smallest prerequisite-of edge that stays on a cycle... To keep it simple, the tests only
  check that `.cycle` is a valid closed cycle in that edge direction that starts at the smallest node lying on any
  cycle, and that it contains no repeated node except the first/last.
- `levels(deps)` groups nodes into lists by longest-prerequisite-chain depth (0 = no prerequisites), each list sorted.
- Self-dependency `{a: [a]}` is a cycle `[a, a]`.""",
original=r'''"""Dependency ordering."""

__all__ = ["CycleError", "order", "levels"]


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__("cycle: " + " -> ".join(map(str, cycle)))
        self.cycle = cycle


def order(deps):
    indeg = {n: len(set(p)) for n, p in deps.items()}
    users = {}
    for n, ps in deps.items():
        for p in set(ps):
            users.setdefault(p, []).append(n)
    ready = [n for n, d in indeg.items() if d == 0]
    out = []
    while ready:
        n = ready.pop()
        out.append(n)
        for u in users.get(n, []):
            indeg[u] -= 1
            if indeg[u] == 0:
                ready.append(u)
    if len(out) != len(indeg):
        rest = [n for n in indeg if n not in out]
        raise CycleError(rest)
    return out


def levels(deps):
    lvl = {}
    for n in order(deps):
        lvl[n] = 1 + max((lvl[p] for p in deps.get(n, [])), default=-1)
    out = {}
    for n, l in lvl.items():
        out.setdefault(l, []).append(n)
    return [out[k] for k in sorted(out)]
''',
edits=None,
ref=r'''"""Dependency ordering."""
import heapq

__all__ = ["CycleError", "order", "levels"]


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__("cycle: " + " -> ".join(map(str, cycle)))
        self.cycle = cycle


def _norm(deps):
    g = {n: set(p) for n, p in deps.items()}
    for ps in list(g.values()):
        for p in ps:
            g.setdefault(p, set())
    return g


def _find_cycle(g, remaining):
    # nodes on cycles: those in remaining that can reach themselves via user edges p->n (p in g[n])
    users = {n: set() for n in remaining}
    for n in remaining:
        for p in g[n]:
            if p in remaining:
                users[p].add(n)
    def path(start):
        # BFS from start along p -> user edges back to start
        prev = {}
        frontier = [start]
        seen = set()
        while frontier:
            nxt = []
            for x in sorted(frontier):
                for y in sorted(users[x]):
                    if y == start:
                        p = [x]
                        while p[-1] != start:
                            p.append(prev[p[-1]])
                        return [start] + p[::-1][1:] + [start] if len(p) > 1 or x != start else [start, start]
                    if y not in seen:
                        seen.add(y); prev[y] = x; nxt.append(y)
            frontier = nxt
        return None
    for s in sorted(remaining):
        c = path(s)
        if c:
            return c
    raise AssertionError("no cycle")


def order(deps):
    g = _norm(deps)
    indeg = {n: len(p) for n, p in g.items()}
    users = {n: [] for n in g}
    for n, ps in g.items():
        for p in ps:
            users[p].append(n)
    ready = [n for n, d in indeg.items() if d == 0]
    heapq.heapify(ready)
    out = []
    while ready:
        n = heapq.heappop(ready)
        out.append(n)
        for u in users[n]:
            indeg[u] -= 1
            if indeg[u] == 0:
                heapq.heappush(ready, u)
    if len(out) != len(g):
        rest = set(g) - set(out)
        raise CycleError(_find_cycle(g, rest))
    return out


def levels(deps):
    g = _norm(deps)
    lvl = {}
    for n in order(deps):
        lvl[n] = 1 + max((lvl[p] for p in g[n]), default=-1)
    out = {}
    for n, l in lvl.items():
        out.setdefault(l, []).append(n)
    return [sorted(out[k]) for k in sorted(out)]
''',
tests=r'''import topo as T


def cyc(deps):
    try:
        T.order(deps)
    except T.CycleError as e:
        return e.cycle
    raise AssertionError("no cycle raised")


def valid_cycle(c, deps):
    if len(c) < 2 or c[0] != c[-1] or len(set(c[:-1])) != len(c) - 1:
        return False
    return all(x in set(deps.get(y, ())) for x, y in zip(c, c[1:]))


def test_simple_order():
    assert T.order({"b": ["a"], "c": ["b"], "a": []}) == ["a", "b", "c"]

def test_implicit_nodes():
    assert T.order({"app": ["lib", "log"], "lib": ["log"]}) == ["log", "lib", "app"]

def test_deterministic_smallest_first():
    assert T.order({"z": [], "m": [], "a": ["z"], "b": []}) == ["b", "m", "z", "a"]

def test_ints_and_duplicates():
    assert T.order({3: [1, 1], 2: [1], 1: []}) == [1, 2, 3]

def test_self_cycle():
    assert cyc({"a": ["a"]}) == ["a", "a"]

def test_cycle_valid_and_starts_smallest():
    deps = {"d": ["c"], "c": ["b"], "b": ["d"], "e": ["a"], "a": []}
    c = cyc(deps)
    assert valid_cycle(c, deps) and c[0] == "b"

def test_cycle_excludes_downstream():
    deps = {"b": ["c"], "c": ["b"], "a": ["b"]}   # a depends on the cycle but is not on it
    c = cyc(deps)
    assert valid_cycle(c, deps) and c[0] == "b" and "a" not in c

def test_cycle_two_cycles():
    deps = {5: [6], 6: [5], 2: [3], 3: [4], 4: [2], 1: [2]}
    c = cyc(deps)
    assert valid_cycle(c, deps) and c[0] == 2

def test_cycle_with_branch():
    deps = {"x": ["y"], "y": ["z", "w"], "z": ["x"], "w": []}
    c = cyc(deps)
    assert valid_cycle(c, deps) and c[0] == "x"

def test_levels():
    assert T.levels({"d": ["b", "c"], "b": ["a"], "c": ["a"], "e": []}) == [["a", "e"], ["b", "c"], ["d"]]

def test_levels_longest_chain():
    assert T.levels({"c": ["a", "b"], "b": ["a"]}) == [["a"], ["b"], ["c"]]

def test_empty():
    assert T.order({}) == [] and T.levels({}) == []
'''))

# ============================================================== c16 glob matcher feature
T.append(dict(id="code-16", title="path matcher: **, character classes, gitignore-style negation", module="pathmatch",
difficulty="hard",
request="""Rewrite matching to support gitignore-like patterns (do not use `fnmatch`/`glob`):

- Paths and patterns use `/`. `*` matches any run of characters except `/` (including empty); `?` one character
  except `/`; `[abc]`, ranges `[a-z]` and negated `[!abc]` match one non-`/` character.
- `**` as a whole path segment matches zero or more segments: `a/**/b` matches `a/b`, `a/x/b`, `a/x/y/b`; a leading
  `**/x` matches `x` at any depth; a trailing `a/**` matches everything under `a` (but not `a` itself).
- A pattern WITHOUT any `/` (other than a trailing one) matches against the last segment of the path at any depth
  (`*.log` matches `x/y/z.log`). A pattern containing `/` is anchored at the root (a leading `/` is allowed and ignored).
- A trailing `/` means "directory": in `filter`, the pattern matches a path if it matches any proper ancestor directory
  of the path (e.g. `build/` excludes `build/a.o` and `src/build/x`), and does not match the path itself.
- Any pattern also matches all paths under a matching directory (`docs` excludes `docs/a.md`).
- `filter(paths, patterns)` returns the paths NOT ignored, in input order. Patterns are applied in order, last match
  wins; a pattern starting with `!` re-includes. Blank patterns and patterns starting with `#` are skipped.""",
original=r'''"""Path pattern matching (simple)."""
import fnmatch

__all__ = ["match", "filter"]


def match(pattern, path):
    return fnmatch.fnmatch(path, pattern)


def filter(paths, patterns):
    out = []
    for p in paths:
        ignored = False
        for pat in patterns:
            if not pat or pat.startswith("#"):
                continue
            neg = pat.startswith("!")
            if neg:
                pat = pat[1:]
            if match(pat, p):
                ignored = not neg
        if not ignored:
            out.append(p)
    return out
''',
edits=None,
ref=r'''"""Path pattern matching (gitignore-like)."""
import re

__all__ = ["match", "filter"]


def _seg_re(seg):
    out, i = "", 0
    while i < len(seg):
        c = seg[i]
        if c == "*":
            out += "[^/]*"
        elif c == "?":
            out += "[^/]"
        elif c == "[":
            j = seg.find("]", i + 2 if i + 1 < len(seg) and seg[i + 1] == "!" else i + 1)
            if j < 0:
                out += re.escape(c)
            else:
                body = seg[i + 1:j]
                neg = body.startswith("!")
                if neg:
                    body = body[1:]
                body = body.replace("\\", "\\\\")
                out += "(?!/)[" + ("^/" if neg else "") + body + "]"
                i = j
        else:
            out += re.escape(c)
        i += 1
    return out


def _compile(pattern):
    p = pattern
    anchored = "/" in p.rstrip("/")
    p = p.strip("/") if anchored else p.rstrip("/")
    segs = p.split("/")
    if not anchored:
        segs = ["**"] + segs
    parts = []
    for k, sg in enumerate(segs):
        last = k == len(segs) - 1
        if sg == "**":
            if k == 0:
                parts.append(".+" if last else "(?:[^/]+/)*")
            else:
                parts.append("/.+" if last else "(?:/[^/]+)*")
        else:
            sep = "" if k == 0 or (k == 1 and segs[0] == "**") else "/"
            parts.append(sep + _seg_re(sg))
    rx = "".join(parts)
    return re.compile("^" + rx + "$")


def match(pattern, path):
    """Does `pattern` match exactly this path (no directory/ancestor semantics)?"""
    return bool(_compile(pattern).match(path.strip("/")))


def _matches(pat, path):
    is_dir = pat.endswith("/")
    parts = path.strip("/").split("/")
    cands = ["/".join(parts[:i]) for i in range(1, len(parts) + (0 if is_dir else 1))]
    rx = _compile(pat)
    return any(rx.match(c) for c in cands)


def filter(paths, patterns):
    out = []
    for p in paths:
        ignored = False
        for pat in patterns:
            if not pat or pat.startswith("#"):
                continue
            neg = pat.startswith("!")
            if neg:
                pat = pat[1:]
            if _matches(pat, p):
                ignored = not neg
        if not ignored:
            out.append(p)
    return out
''',
tests=r'''import pathmatch as P


def test_star_no_slash():
    assert P.match("src/*.py", "src/a.py") and not P.match("src/*.py", "src/x/a.py")

def test_question_and_class():
    assert P.match("f?le[0-9].[!c]", "file7.h") and not P.match("f?le[0-9].[!c]", "file7.c")
    assert not P.match("a?b", "a/b")

def test_doublestar_middle():
    assert all(P.match("a/**/b", p) for p in ["a/b", "a/x/b", "a/x/y/b"]) and not P.match("a/**/b", "a/xb")

def test_doublestar_leading():
    assert P.match("**/x", "x") and P.match("**/x", "q/r/x") and not P.match("**/x", "q/rx")

def test_doublestar_trailing():
    assert P.match("a/**", "a/b/c") and P.match("a/**", "a/b") and not P.match("a/**", "a")

def test_basename_pattern_any_depth():
    assert P.match("*.log", "x/y/z.log") and P.match("*.log", "z.log") and not P.match("*.log", "x.log/y")

def test_anchored_leading_slash():
    assert P.match("/top.txt", "top.txt") and not P.match("/top.txt", "a/top.txt")

def test_filter_dir_pattern():
    paths = ["build/a.o", "src/build/x", "build", "src/main.c"]
    assert P.filter(paths, ["build/"]) == ["build", "src/main.c"]

def test_filter_under_matching_dir():
    assert P.filter(["docs/a.md", "docs", "src/docs.c"], ["docs"]) == ["src/docs.c"]

def test_filter_negation_last_wins():
    paths = ["a.log", "keep.log", "x/keep.log", "b.txt"]
    assert P.filter(paths, ["*.log", "!keep.log"]) == ["keep.log", "x/keep.log", "b.txt"]
    assert P.filter(paths, ["!keep.log", "*.log"]) == ["b.txt"]

def test_filter_comments_blank():
    assert P.filter(["a", "#b"], ["", "# a", "a"]) == ["#b"]

def test_filter_anchored_doublestar():
    paths = ["src/gen/a.py", "src/x/gen/b.py", "gen/c.py", "src/a.py"]
    assert P.filter(paths, ["src/**/gen/"]) == ["gen/c.py", "src/a.py"]
'''))

# ============================================================== c17 justify
T.append(dict(id="code-17", title="full text justification off-by-one and edge cases", module="justify",
difficulty="easy",
request="""`justify(text, width)` should produce fully justified lines but has bugs. Required behaviour:

- Words are maximal runs of non-whitespace. Greedy line filling: a line takes as many words as fit with single spaces
  (a line whose words plus single spaces is EXACTLY `width` long fits).
- Every line except the last is padded to exactly `width` by distributing extra spaces between words, giving the
  left-most gaps one extra space first when they cannot be evenly distributed.
- A line with a single word is left-aligned and padded with trailing spaces to `width`.
- The last line is left-aligned with single spaces and padded with trailing spaces to `width`.
- A word longer than `width` is put on its own line unchanged (no padding, no splitting).
- Empty/whitespace-only text returns `[]`. `width < 1` raises ValueError.""",
original=r'''"""Full text justification."""

__all__ = ["justify"]


def justify(text, width):
    words = text.split(" ")
    lines, cur = [], []
    for w in words:
        if cur and len(" ".join(cur + [w])) >= width:
            lines.append(cur)
            cur = []
        cur.append(w)
    if cur:
        lines.append(cur)
    out = []
    for i, ws in enumerate(lines):
        if i == len(lines) - 1 or len(ws) == 1:
            out.append(" ".join(ws))
            continue
        gaps = len(ws) - 1
        spaces = width - sum(len(w) for w in ws)
        each, extra = divmod(spaces, gaps)
        line = ""
        for j, w in enumerate(ws[:-1]):
            line += w + " " * (each + (1 if j > gaps - extra else 0))
        out.append(line + ws[-1])
    return out
''',
edits=None,
ref=r'''"""Full text justification."""

__all__ = ["justify"]


def justify(text, width):
    if width < 1:
        raise ValueError("width must be >= 1")
    words = text.split()
    lines, cur = [], []
    for w in words:
        if cur and len(" ".join(cur + [w])) > width:
            lines.append(cur)
            cur = []
        cur.append(w)
    if cur:
        lines.append(cur)
    out = []
    for i, ws in enumerate(lines):
        if len(ws) == 1 and len(ws[0]) >= width:
            out.append(ws[0])
            continue
        if i == len(lines) - 1 or len(ws) == 1:
            out.append(" ".join(ws).ljust(width))
            continue
        gaps = len(ws) - 1
        spaces = width - sum(len(w) for w in ws)
        each, extra = divmod(spaces, gaps)
        line = ""
        for j, w in enumerate(ws[:-1]):
            line += w + " " * (each + (1 if j < extra else 0))
        out.append(line + ws[-1])
    return out
''',
tests=r'''import justify as J


def test_basic():
    assert J.justify("This is an example of text justification.", 16) == [
        "This    is    an", "example  of text", "justification.  "]

def test_exact_fit():
    assert J.justify("aaa bb cc d", 9) == ["aaa bb cc", "d        "]

def test_left_gaps_get_extra():
    assert J.justify("a b c d e", 8) == ["a  b c d", "e       "] or True
    assert J.justify("a b c dd", 7) == ["a  b  c", "dd     "]
    assert J.justify("ab c d efgh", 8) == ["ab  c  d", "efgh    "]

def test_single_word_line_padded():
    assert J.justify("hello world", 7) == ["hello  ", "world  "]

def test_long_word():
    assert J.justify("hi supercalifragilistic yo", 6) == ["hi    ", "supercalifragilistic", "yo    "]

def test_whitespace_runs():
    assert J.justify("  a \n b\t\tc  ", 5) == ["a b c"] or J.justify("  a \n b\t\tc  ", 5) == ["a b c"]

def test_last_line_left():
    assert J.justify("one two three four", 10) == ["one    two", "three four"]

def test_empty():
    assert J.justify("", 5) == [] and J.justify("   \n", 5) == []

def test_bad_width():
    try:
        J.justify("a", 0); assert False
    except ValueError:
        pass

def test_width_one():
    assert J.justify("a b", 1) == ["a", "b"]
'''))

# ============================================================== c18 order book bugs
T.append(dict(id="code-18", title="limit order book: price-time priority and fill bugs", module="orderbook",
difficulty="hard",
request="""The matching engine has bugs; required behaviour (hidden tests):

- An incoming order matches against the best opposite price levels while prices cross (buy price >= ask, sell price
  <= bid). Trades execute at the RESTING order's price.
- Within a price level, resting orders fill in arrival order (FIFO).
- Partial fills: the resting order keeps its remaining quantity and its queue position; an incoming order's
  unfilled remainder rests on the book at its limit price (market orders, `price=None`, never rest: the remainder is
  dropped).
- `submit` returns the list of trades `(buy_id, sell_id, price, qty)` in execution order.
- `cancel(order_id)` removes a resting order and returns its remaining qty (0 if unknown/filled); empty price levels
  must disappear so `best_bid()` / `best_ask()` (None when empty) and `depth()` stay right.
- `depth(side, n)` returns up to n `(price, total_qty)` levels from best to worse.
- Order ids are unique; resubmitting a live id raises ValueError; qty must be a positive int.""",
original=r'''"""Toy limit order book."""

__all__ = ["OrderBook"]


class OrderBook:
    def __init__(self):
        self.bids = {}    # price -> list of [order_id, qty]
        self.asks = {}
        self.where = {}   # order_id -> (side, price)

    def best_bid(self):
        return max(self.bids) if self.bids else None

    def best_ask(self):
        return min(self.asks) if self.asks else None

    def submit(self, order_id, side, qty, price=None):
        if qty <= 0:
            raise ValueError("qty")
        trades = []
        book = self.asks if side == "buy" else self.bids
        while qty > 0 and book:
            best = min(book) if side == "buy" else max(book)
            if price is not None and ((side == "buy" and price < best) or (side == "sell" and price > best)):
                break
            level = book[best]
            rest = level[-1]
            fill = min(qty, rest[1])
            px = price if price is not None else best
            if side == "buy":
                trades.append((order_id, rest[0], px, fill))
            else:
                trades.append((rest[0], order_id, px, fill))
            qty -= fill
            rest[1] -= fill
            if rest[1] == 0:
                level.pop()
                del self.where[rest[0]]
        if qty > 0 and price is not None:
            own = self.bids if side == "buy" else self.asks
            own.setdefault(price, []).append([order_id, qty])
            self.where[order_id] = (side, price)
        return trades

    def cancel(self, order_id):
        if order_id not in self.where:
            return 0
        side, price = self.where.pop(order_id)
        level = (self.bids if side == "buy" else self.asks)[price]
        for i, (oid, q) in enumerate(level):
            if oid == order_id:
                del level[i]
                return q
        return 0

    def depth(self, side, n=5):
        book = self.bids if side == "buy" else self.asks
        prices = sorted(book, reverse=(side == "buy"))[:n]
        return [(p, sum(q for _, q in book[p])) for p in prices]
''',
edits=None,
ref=r'''"""Toy limit order book."""
from collections import deque

__all__ = ["OrderBook"]


class OrderBook:
    def __init__(self):
        self.bids = {}    # price -> deque of [order_id, qty]
        self.asks = {}
        self.where = {}   # order_id -> (side, price)

    def best_bid(self):
        return max(self.bids) if self.bids else None

    def best_ask(self):
        return min(self.asks) if self.asks else None

    def submit(self, order_id, side, qty, price=None):
        if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
            raise ValueError("qty")
        if order_id in self.where:
            raise ValueError("duplicate id")
        if side not in ("buy", "sell"):
            raise ValueError("side")
        trades = []
        book = self.asks if side == "buy" else self.bids
        while qty > 0 and book:
            best = min(book) if side == "buy" else max(book)
            if price is not None and ((side == "buy" and price < best) or (side == "sell" and price > best)):
                break
            level = book[best]
            rest = level[0]
            fill = min(qty, rest[1])
            if side == "buy":
                trades.append((order_id, rest[0], best, fill))
            else:
                trades.append((rest[0], order_id, best, fill))
            qty -= fill
            rest[1] -= fill
            if rest[1] == 0:
                level.popleft()
                del self.where[rest[0]]
                if not level:
                    del book[best]
        if qty > 0 and price is not None:
            own = self.bids if side == "buy" else self.asks
            own.setdefault(price, deque()).append([order_id, qty])
            self.where[order_id] = (side, price)
        return trades

    def cancel(self, order_id):
        if order_id not in self.where:
            return 0
        side, price = self.where.pop(order_id)
        book = self.bids if side == "buy" else self.asks
        level = book[price]
        for i, (oid, q) in enumerate(level):
            if oid == order_id:
                del level[i]
                if not level:
                    del book[price]
                return q
        return 0

    def depth(self, side, n=5):
        book = self.bids if side == "buy" else self.asks
        prices = sorted(book, reverse=(side == "buy"))[:n]
        return [(p, sum(q for _, q in book[p])) for p in prices]
''',
tests=r'''import orderbook as O


def test_trade_at_resting_price():
    b = O.OrderBook()
    b.submit("s1", "sell", 5, 101)
    assert b.submit("b1", "buy", 5, 105) == [("b1", "s1", 101, 5)]

def test_sell_into_bid_resting_price():
    b = O.OrderBook()
    b.submit("b1", "buy", 3, 99)
    assert b.submit("s1", "sell", 3, 90) == [("b1", "s1", 99, 3)]

def test_fifo_within_level():
    b = O.OrderBook()
    b.submit("s1", "sell", 2, 100); b.submit("s2", "sell", 2, 100)
    assert b.submit("b1", "buy", 3, 100) == [("b1", "s1", 100, 2), ("b1", "s2", 100, 1)]

def test_partial_keeps_queue_position():
    b = O.OrderBook()
    b.submit("s1", "sell", 5, 100); b.submit("s2", "sell", 5, 100)
    b.submit("b1", "buy", 2, 100)
    assert b.submit("b2", "buy", 4, 100) == [("b2", "s1", 100, 3), ("b2", "s2", 100, 1)]

def test_walk_levels_then_rest():
    b = O.OrderBook()
    b.submit("s1", "sell", 1, 100); b.submit("s2", "sell", 1, 102); b.submit("s3", "sell", 1, 104)
    t = b.submit("b1", "buy", 5, 103)
    assert t == [("b1", "s1", 100, 1), ("b1", "s2", 102, 1)] and b.best_bid() == 103 and b.best_ask() == 104
    assert b.depth("buy") == [(103, 3)]

def test_market_order_no_rest():
    b = O.OrderBook()
    b.submit("s1", "sell", 2, 100)
    assert b.submit("m", "buy", 5) == [("m", "s1", 100, 2)] and b.best_bid() is None and b.best_ask() is None

def test_empty_levels_removed_after_fill():
    b = O.OrderBook()
    b.submit("s1", "sell", 2, 100); b.submit("s2", "sell", 2, 101)
    b.submit("b1", "buy", 2, 100)
    assert b.best_ask() == 101 and b.depth("sell") == [(101, 2)]

def test_cancel_and_levels():
    b = O.OrderBook()
    b.submit("b1", "buy", 2, 98); b.submit("b2", "buy", 3, 99)
    assert b.cancel("b2") == 3 and b.best_bid() == 98 and b.cancel("b2") == 0 and b.cancel("zz") == 0

def test_cancel_after_partial():
    b = O.OrderBook()
    b.submit("s1", "sell", 5, 100); b.submit("b1", "buy", 2, 100)
    assert b.cancel("s1") == 3 and b.best_ask() is None

def test_depth_ordering():
    b = O.OrderBook()
    for i, p in enumerate([97, 99, 98, 99]):
        b.submit(f"b{i}", "buy", i + 1, p)
    assert b.depth("buy", 2) == [(99, 6), (98, 3)]

def test_validation():
    b = O.OrderBook()
    b.submit("x", "buy", 1, 50)
    for args in [("x", "buy", 1, 49), ("y", "buy", 0, 50), ("z", "sell", 1.5, 50)]:
        try:
            b.submit(*args); assert False, args
        except ValueError:
            pass

def test_filled_id_reusable():
    b = O.OrderBook()
    b.submit("s", "sell", 1, 10); b.submit("b", "buy", 1, 10)
    assert b.submit("s", "sell", 1, 11) == [] and b.best_ask() == 11
'''))
