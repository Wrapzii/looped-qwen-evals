import pathmatch as P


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
