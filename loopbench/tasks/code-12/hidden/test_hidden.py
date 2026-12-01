import money as M


def bad(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def test_sum_exact_thirds():
    assert M.allocate(100, [1, 1, 1]) == [34, 33, 33]

def test_largest_remainder():
    assert M.allocate(10, [1, 2, 3, 4]) == [1, 2, 3, 4] and M.allocate(7, [5, 3, 2]) == [4, 2, 1]

def test_ties_lower_index():
    assert M.allocate(2, [1, 1, 1]) == [1, 1, 0]

def test_float_weights():
    r = M.allocate(1000, [0.1, 0.2, 0.7])
    assert r == [100, 200, 700]

def test_negative_amount():
    assert M.allocate(-5, [1, 1]) == [-3, -2] and sum(M.allocate(-101, [3, 3, 1])) == -101

def test_zero_weights():
    assert M.allocate(9, [0, 1, 0, 2]) == [0, 3, 0, 6]

def test_errors():
    assert bad(lambda: M.allocate(5, [0, 0])) and bad(lambda: M.allocate(5, [])) and bad(lambda: M.allocate(5, [1, -1]))

def test_big_exact():
    w = [3, 7, 11, 13, 17]
    for amt in (0, 1, 999_999_999_999, 12345):
        r = M.allocate(amt, w)
        assert sum(r) == amt and all(abs(p - amt * x / 51) < 1 for p, x in zip(r, w))

def test_split_even():
    assert M.split_even(10, 3) == [4, 3, 3] and bad(lambda: M.split_even(10, 0))

def test_format():
    assert M.format_cents(-123456) == "-$1,234.56" and M.format_cents(5) == "$0.05" and M.format_cents(100000000) == "$1,000,000.00"
