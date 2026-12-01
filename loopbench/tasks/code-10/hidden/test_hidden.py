import ratelimit as L


class Clock:
    def __init__(self): self.t = 50.0
    def __call__(self): return self.t


def bucket(rate=2.0, burst=5):
    c = Clock()
    return L.TokenBucket(rate, burst, c), c


def test_starts_full():
    b, _ = bucket()
    assert all(b.acquire() for _ in range(5)) and not b.acquire()

def test_fractional_refill_accumulates():
    b, c = bucket(rate=1.0, burst=3)
    for _ in range(3): b.acquire()
    for _ in range(4):
        c.t += 0.25
        b.retry_after(1)
    assert b.acquire() and not b.acquire()

def test_refill_capped_at_burst():
    b, c = bucket(rate=10.0, burst=4)
    c.t += 100
    assert b.acquire(4) and not b.acquire(1)

def test_all_or_nothing():
    b, c = bucket(rate=1.0, burst=5)
    b.acquire(4)
    assert not b.acquire(2) and b.acquire(1)

def test_bad_n():
    b, _ = bucket(burst=5)
    for n in (0, -1, 6):
        try:
            b.acquire(n); assert False
        except ValueError:
            pass

def test_retry_after_values():
    b, c = bucket(rate=2.0, burst=5)
    assert b.retry_after(5) == 0.0
    b.acquire(5)
    assert abs(b.retry_after(1) - 0.5) < 1e-9 and abs(b.retry_after(3) - 1.5) < 1e-9
    c.t += 0.5
    assert abs(b.retry_after(3) - 1.0) < 1e-9 and b.acquire(1)

def test_retry_after_does_not_consume():
    b, _ = bucket()
    b.retry_after(5); b.retry_after(5)
    assert b.acquire(5)

def test_clock_backwards():
    b, c = bucket(rate=1.0, burst=5)
    b.acquire(5); c.t -= 10
    assert not b.acquire()
    c.t += 1.0
    assert b.acquire() and not b.acquire()

def test_keyed_independent():
    c = Clock()
    k = L.KeyedLimiter(1.0, 2, c)
    assert k.acquire("a") and k.acquire("a") and not k.acquire("a") and k.acquire("b")

def test_keyed_prune():
    c = Clock()
    k = L.KeyedLimiter(1.0, 2, c)
    k.acquire("a")
    c.t = 51.0; k.acquire("b", 2)
    c.t = 51.5; k.acquire("c")
    c.t = 53.0
    assert k.prune(2.5) == 1 and set(k.buckets) == {"b", "c"}
    k.acquire("e", 2)
    c.t = 54.0
    assert k.prune(1.0) == 2 and set(k.buckets) == {"e"}
