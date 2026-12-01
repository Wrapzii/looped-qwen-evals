import semver as S


def bad(s):
    try:
        S.parse(s)
    except ValueError:
        return True
    return False


def test_parse_pre_build():
    v = S.parse("1.2.3-rc.1+exp.sha")
    assert str(v) == "1.2.3-rc.1+exp.sha"

def test_reject_leading_zeros_and_empty():
    assert bad("01.2.3") and bad("1.2.3-alpha.01") and bad("1.2.3-") and bad("1.2.3-a..b") and bad("1.2.3+")

def test_accept_zero_and_hyphen_ids():
    assert str(S.parse("0.0.0-0.x-y.0a")) == "0.0.0-0.x-y.0a"

def test_spec_ordering():
    seq = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2", "1.0.0-beta.11",
           "1.0.0-rc.1", "1.0.0"]
    vs = [S.parse(x) for x in seq]
    assert all(a < b for a, b in zip(vs, vs[1:]))
    assert sorted(reversed(vs)) == vs

def test_build_ignored():
    assert S.parse("1.0.0+a") == S.parse("1.0.0+b") and hash(S.parse("1.0.0+a")) == hash(S.parse("1.0.0"))

def test_regression_basic_compare():
    assert S.parse("1.10.0") > S.parse("1.9.9") and S.parse("2.0.0").bump("minor") == S.parse("2.1.0")

def test_simple_comparators():
    assert S.satisfies("1.2.3", ">=1.2.0 <1.3.0") and not S.satisfies("1.3.0", ">=1.2.0 <1.3.0")
    assert S.satisfies("1.2.3", "1.2.3") and S.satisfies("1.2.3", "=1.2.3") and not S.satisfies("1.2.4", "<=1.2.3")

def test_or():
    assert S.satisfies("3.0.0", "<2.0.0 || >=3.0.0") and not S.satisfies("2.5.0", "<2.0.0 || >=3.0.0")

def test_caret():
    assert S.satisfies("1.9.9", "^1.2.3") and not S.satisfies("2.0.0", "^1.2.3") and not S.satisfies("1.2.2", "^1.2.3")

def test_caret_zero():
    assert S.satisfies("0.2.9", "^0.2.3") and not S.satisfies("0.3.0", "^0.2.3")
    assert S.satisfies("0.0.3", "^0.0.3") and not S.satisfies("0.0.4", "^0.0.3")

def test_tilde():
    assert S.satisfies("1.2.9", "~1.2.3") and not S.satisfies("1.3.0", "~1.2.3")

def test_prerelease_excluded():
    assert not S.satisfies("1.5.0-beta", ">=1.0.0 <2.0.0") and not S.satisfies("2.0.0-rc.1", "^1.2.3")

def test_prerelease_included_same_tuple():
    assert S.satisfies("1.2.3-beta.4", ">=1.2.3-beta.2 <1.3.0") and not S.satisfies("1.2.4-beta.4", ">=1.2.3-beta.2 <1.3.0")

def test_prerelease_below_bound():
    assert not S.satisfies("1.2.3-alpha", ">=1.2.3-beta.2")

def test_prerelease_caret():
    assert S.satisfies("1.2.3-rc.2", "^1.2.3-rc.1") and S.satisfies("1.4.0", "^1.2.3-rc.1")
