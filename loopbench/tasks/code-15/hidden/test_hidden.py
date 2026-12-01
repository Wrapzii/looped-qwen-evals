import topo as T


def cyc(deps):
    try:
        T.order(deps)
    except T.CycleError as e:
        return e.cycle
    raise AssertionError("no cycle raised")


def valid_cycle(c, deps):
    if len(c) < 2 or c[0] != c[-1] or len(set(c[:-1])) != len(c) - 1:
        return False
    return all(x in set(deps.get(y, ())) for x, y in zip(c, c[1:]))


def test_simple_order():
    assert T.order({"b": ["a"], "c": ["b"], "a": []}) == ["a", "b", "c"]

def test_implicit_nodes():
    assert T.order({"app": ["lib", "log"], "lib": ["log"]}) == ["log", "lib", "app"]

def test_deterministic_smallest_first():
    assert T.order({"z": [], "m": [], "a": ["z"], "b": []}) == ["b", "m", "z", "a"]

def test_ints_and_duplicates():
    assert T.order({3: [1, 1], 2: [1], 1: []}) == [1, 2, 3]

def test_self_cycle():
    assert cyc({"a": ["a"]}) == ["a", "a"]

def test_cycle_valid_and_starts_smallest():
    deps = {"d": ["c"], "c": ["b"], "b": ["d"], "e": ["a"], "a": []}
    c = cyc(deps)
    assert valid_cycle(c, deps) and c[0] == "b"

def test_cycle_excludes_downstream():
    deps = {"b": ["c"], "c": ["b"], "a": ["b"]}   # a depends on the cycle but is not on it
    c = cyc(deps)
    assert valid_cycle(c, deps) and c[0] == "b" and "a" not in c

def test_cycle_two_cycles():
    deps = {5: [6], 6: [5], 2: [3], 3: [4], 4: [2], 1: [2]}
    c = cyc(deps)
    assert valid_cycle(c, deps) and c[0] == 2

def test_cycle_with_branch():
    deps = {"x": ["y"], "y": ["z", "w"], "z": ["x"], "w": []}
    c = cyc(deps)
    assert valid_cycle(c, deps) and c[0] == "x"

def test_levels():
    assert T.levels({"d": ["b", "c"], "b": ["a"], "c": ["a"], "e": []}) == [["a", "e"], ["b", "c"], ["d"]]

def test_levels_longest_chain():
    assert T.levels({"c": ["a", "b"], "b": ["a"]}) == [["a"], ["b"], ["c"]]

def test_empty():
    assert T.order({}) == [] and T.levels({}) == []
