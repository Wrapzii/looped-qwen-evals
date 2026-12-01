import ttlcache as T


class Clock:
    def __init__(self): self.t = 1000.0
    def __call__(self): return self.t


def mk(cap=2, ttl=None):
    c = Clock()
    return T.TTLCache(cap, ttl=ttl, clock=c), c


def test_get_refreshes_recency():
    c, _ = mk(2)
    c.put("a", 1); c.put("b", 2); c.get("a"); c.put("c", 3)
    assert "a" in c and "b" not in c

def test_put_existing_refreshes_recency():
    c, _ = mk(2)
    c.put("a", 1); c.put("b", 2); c.put("a", 10); c.put("c", 3)
    assert c.get("a") == 10 and "b" not in c

def test_put_existing_resets_ttl():
    c, clk = mk(3, ttl=10)
    c.put("a", 1); clk.t += 8; c.put("a", 2); clk.t += 8
    assert c.get("a") == 2

def test_expired_not_returned():
    c, clk = mk(3, ttl=5)
    c.put("a", 1); clk.t += 5
    assert c.get("a", "dflt") == "dflt"

def test_len_excludes_expired():
    c, clk = mk(3, ttl=5)
    c.put("a", 1); c.put("b", 2, ttl=50); clk.t += 6
    assert len(c) == 1

def test_expired_purged_before_eviction():
    c, clk = mk(2)
    c.put("live", 1); c.put("short", 2, ttl=1); clk.t += 2; c.put("new", 3)
    assert "live" in c and "new" in c and c.stats()["evictions"] == 0

def test_eviction_still_lru_when_all_live():
    c, _ = mk(2)
    c.put("a", 1); c.put("b", 2); c.put("c", 3)
    assert c.keys() == ["b", "c"] and c.stats()["evictions"] == 1

def test_stats_expired_miss():
    c, clk = mk(2, ttl=1)
    c.put("a", 1); c.get("a"); clk.t += 1; c.get("a")
    s = c.stats()
    assert s["hits"] == 1 and s["misses"] == 1 and s["expired"] == 1

def test_expired_counter_once():
    c, clk = mk(2, ttl=1)
    c.put("a", 1); clk.t += 5; len(c); c.get("a"); len(c)
    assert c.stats()["expired"] == 1

def test_per_entry_ttl_override():
    c, clk = mk(3, ttl=100)
    c.put("a", 1, ttl=1); c.put("b", 2); clk.t += 2
    assert "a" not in c and c.get("b") == 2

def test_no_ttl_never_expires():
    c, clk = mk(2)
    c.put("a", 1); clk.t += 1e9
    assert c.get("a") == 1

def test_delete_and_capacity_validation():
    c, _ = mk(2)
    c.put("a", 1)
    assert c.delete("a") and not c.delete("a")
    try:
        T.TTLCache(0)
        assert False
    except ValueError:
        pass
