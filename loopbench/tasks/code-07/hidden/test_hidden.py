import treewalk as W

DOC = {"a": {"b": 1, "c": [2, {"d": 3}, []]}, "e.f": {}, "g": [[], [4]], "h": None}


def deep(n, leaf=7):
    d = leaf
    for i in range(n):
        d = {"k": d} if i % 2 else [d]
    return d


def test_flatten_order():
    assert list(W.flatten(DOC).items()) == [("a.b", 1), ("a.c.0", 2), ("a.c.1.d", 3), ("a.c.2", []), ("e.f", {}),
                                            ("g.0", []), ("g.1.0", 4), ("h", None)]

def test_flatten_scalar():
    assert W.flatten(5) == {"": 5} and W.flatten({}) == {"": {}}

def test_depth_count_small():
    assert W.depth(DOC) == 4 and W.depth(3) == 0 and W.depth([1]) == 1 and W.count_leaves(DOC) == 8

def test_find_paths_preorder():
    assert W.find_paths(DOC, lambda v: isinstance(v, (list, dict))) == ["", "a", "a.c", "a.c.1", "a.c.2", "e.f", "g", "g.0", "g.1"]

def test_find_paths_leaves():
    assert W.find_paths(DOC, lambda v: isinstance(v, int)) == ["a.b", "a.c.0", "a.c.1.d", "g.1.0"]

def test_unflatten_small():
    assert W.unflatten_keys({"x": [1, {"y": 2}]}) == {("x", 0), ("x", 1, "y")}

def test_deep_flatten():
    f = W.flatten(deep(100000))
    assert len(f) == 1 and list(f.values()) == [7] and list(f)[0].count(".") == 99999

def test_deep_depth():
    assert W.depth(deep(100000)) == 100000

def test_deep_count():
    assert W.count_leaves(deep(100000)) == 1

def test_deep_find():
    p = W.find_paths(deep(100000), lambda v: v == 7)
    assert len(p) == 1 and p[0].endswith("0.k.0")

def test_deep_unflatten():
    (k,) = W.unflatten_keys(deep(100000))
    assert len(k) == 100000 and k[-1] == 0 and k[-2] == "k"

def test_wide_and_deep_mix():
    d = {"w": list(range(1000)), "d": deep(50000, leaf="z")}
    f = W.flatten(d)
    assert len(f) == 1001 and list(f)[0] == "w.0" and list(f.values())[-1] == "z"
