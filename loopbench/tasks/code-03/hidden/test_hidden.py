import calc as C


def err(text, env=None):
    try:
        C.evaluate(text, env)
    except C.CalcError as e:
        return e
    raise AssertionError("no CalcError for " + text)


def test_power_basic():
    assert C.evaluate("2**10") == 1024

def test_power_right_assoc():
    assert C.evaluate("2**3**2") == 512

def test_power_vs_unary():
    assert C.evaluate("-2**2") == -4 and C.evaluate("(-2)**2") == 4

def test_power_negative_exponent():
    assert C.evaluate("2**-1") == 0.5 and C.evaluate("2**-1**2") == 0.5

def test_power_precedence_mul():
    assert C.evaluate("3*2**2") == 12 and C.evaluate("2**2*3") == 12

def test_mod():
    assert C.evaluate("17 % 5 * 2") == 4 and C.evaluate("-7 % 3") == 2

def test_comparisons():
    assert [C.evaluate(s) for s in ["1<2", "2<=2", "3>4", "4>=5", "2==2.0", "1!=1"]] == [1, 1, 0, 0, 1, 0]

def test_comparison_lowest_precedence():
    assert C.evaluate("1 + 2 == 3") == 1 and C.evaluate("2*3 > 5") == 1

def test_comparison_non_assoc():
    err("1 < 2 < 3")

def test_comparison_in_parens_and_args():
    assert C.evaluate("(1<2) + (3<2) + max(1==1, 0)") == 2

def test_error_pos_bad_char():
    assert err("1 + $").pos == 4

def test_error_pos_unexpected_end():
    assert err("1 + ").pos == 4

def test_error_pos_trailing():
    assert err("(1+2) 3").pos == 6

def test_error_pos_unknown_variable():
    assert err("1 + foo", {}).pos == 4

def test_regression_functions_env():
    assert C.evaluate("max(x, 3) - abs(-2) + sqrt(16)", {"x": 10}) == 12.0

def test_regression_division_by_zero():
    err("1/0")
