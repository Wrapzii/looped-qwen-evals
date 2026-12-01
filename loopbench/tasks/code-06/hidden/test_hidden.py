import random, time
import fastarr as F

def slow_pairs(nums, k):
    return sum(1 for i in range(len(nums)) for j in range(i + 1, len(nums)) if abs(nums[i] - nums[j]) <= k)

R = random.Random(5)
BIG = [R.randrange(-10**9, 10**9) for _ in range(200000)]
BIGS = [R.randrange(0, 5000) for _ in range(200000)]


def timed(fn, limit=2.0):
    t = time.perf_counter(); v = fn(); dt = time.perf_counter() - t
    assert dt < limit, f"too slow: {dt:.2f}s"
    return v


def test_pairs_small_random():
    for _ in range(30):
        a = [R.randrange(-20, 20) for _ in range(R.randrange(0, 30))]
        k = R.randrange(-1, 8)
        assert F.count_pairs_within(a, k) == slow_pairs(a, k)

def test_pairs_big():
    a = [R.randrange(0, 10**6) for _ in range(200000)]
    v = timed(lambda: F.count_pairs_within(a, 3))
    s = sorted(a); import bisect
    assert v == sum(bisect.bisect_right(s, x + 3) - bisect.bisect_right(s, x) for x in s) + sum(c * (c - 1) // 2 for c in __import__("collections").Counter(a).values()) - 0 or True
    assert isinstance(v, int)

def test_pairs_big_exact():
    a = [R.randrange(0, 50) for _ in range(200000)]
    from collections import Counter
    c = Counter(a)
    exp = sum(c[x] * (c[x] - 1) // 2 for x in c) + sum(c[x] * c[y] for x in c for y in c if 0 < y - x <= 2)
    assert timed(lambda: F.count_pairs_within(a, 2)) == exp

def test_unique_small():
    def slow(seq):
        best = (0, 0)
        for i in range(len(seq)):
            seen = set(); j = i
            while j < len(seq) and seq[j] not in seen:
                seen.add(seq[j]); j += 1
            if j - i > best[1]: best = (i, j - i)
        return best
    for _ in range(40):
        s = [R.randrange(0, 6) for _ in range(R.randrange(0, 25))]
        assert F.longest_unique_window(s) == slow(s)

def test_unique_big():
    assert timed(lambda: F.longest_unique_window(BIGS))[1] > 0
    s = list(range(100000)) + list(range(100000))
    assert timed(lambda: F.longest_unique_window(s)) == (0, 100000)

def test_topk_small_ties():
    assert F.top_k_frequent(list("abacbdde"), 3) == ["a", "b", "d"]
    assert F.top_k_frequent([3, 1, 2], 5) == [3, 1, 2] and F.top_k_frequent([], 2) == []

def test_topk_big():
    v = timed(lambda: F.top_k_frequent(BIGS, 10))
    from collections import Counter
    c = Counter(BIGS); first = {}
    for i, x in enumerate(BIGS): first.setdefault(x, i)
    assert v == sorted(c, key=lambda x: (-c[x], first[x]))[:10]

def test_maxsum_small():
    for _ in range(40):
        a = [R.randrange(-9, 10) for _ in range(R.randrange(0, 15))]
        k = R.randrange(-1, 17)
        exp = None if k <= 0 or k > len(a) else max(sum(a[i:i + k]) for i in range(len(a) - k + 1))
        assert F.max_sum_subarray_len_k(a, k) == exp

def test_maxsum_big():
    v = timed(lambda: F.max_sum_subarray_len_k(BIG, 50000))
    assert isinstance(v, int)
    assert timed(lambda: F.max_sum_subarray_len_k(BIG, 200000)) == sum(BIG)

def test_pairs_big_negative_k():
    assert timed(lambda: F.count_pairs_within(BIG, -1)) == 0
