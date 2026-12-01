import random, time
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
