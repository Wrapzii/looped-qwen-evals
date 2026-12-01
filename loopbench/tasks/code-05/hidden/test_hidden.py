from datetime import date as D
import ranges as R


def d(n):
    return D(2026, 1, 1).fromordinal(D(2026, 1, 1).toordinal() + n - 1)


def bad(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def test_empty():
    assert R.merge([]) == [] and R.subtract([], [(d(1), d(2))]) == [] and R.total_days([]) == 0

def test_adjacent_merge():
    assert R.merge([(d(1), d(5)), (d(6), d(9))]) == [(d(1), d(9))]

def test_unsorted_dupes_nested():
    assert R.merge([(d(10), d(12)), (d(1), d(3)), (d(2), d(2)), (d(1), d(3)), (d(11), d(20))]) == [(d(1), d(3)), (d(10), d(20))]

def test_gap_of_one_day_not_merged():
    assert R.merge([(d(1), d(5)), (d(7), d(9))]) == [(d(1), d(5)), (d(7), d(9))]

def test_open_ended_absorbs():
    assert R.merge([(d(5), None), (d(1), d(4)), (d(20), d(30))]) == [(d(1), None)]

def test_two_open_ended():
    assert R.merge([(d(9), None), (d(3), None)]) == [(d(3), None)]

def test_bad_ranges():
    assert bad(lambda: R.merge([(d(5), d(4))])) and bad(lambda: R.merge([(None, d(4))]))

def test_subtract_basic_regression():
    assert R.subtract([(d(1), d(10))], [(d(3), d(4))]) == [(d(1), d(2)), (d(5), d(10))]

def test_subtract_adjacent_holes():
    assert R.subtract([(d(1), d(10))], [(d(5), d(6)), (d(3), d(4))]) == [(d(1), d(2)), (d(7), d(10))]

def test_subtract_open_hole():
    assert R.subtract([(d(1), d(10)), (d(20), None)], [(d(8), None)]) == [(d(1), d(7))]

def test_subtract_from_open_range():
    assert R.subtract([(d(1), None)], [(d(3), d(4)), (d(10), d(10))]) == [(d(1), d(2)), (d(5), d(9)), (d(11), None)]

def test_subtract_hole_covers_everything():
    assert R.subtract([(d(3), d(4)), (d(6), d(8))], [(d(1), d(10))]) == []

def test_subtract_result_normal_form():
    assert R.subtract([(d(1), d(3)), (d(4), d(6))], [(d(10), d(11))]) == [(d(1), d(6))]

def test_total_days():
    assert R.total_days([(d(1), d(5)), (d(6), d(6)), (d(3), d(4))]) == 6

def test_total_days_open():
    assert R.total_days([(d(1), d(5)), (d(9), None)]) is None
