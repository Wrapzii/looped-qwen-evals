import inventory as M


def fails(fn, exc=M.InventoryError):
    try:
        fn()
    except exc:
        return True
    return False


def test_class_exists_and_independent():
    a, b = M.Inventory(), M.Inventory()
    a.add_item("x", "X", 5, 2.0)
    assert fails(lambda: b.available("x")) and a.available("x") == 5

def test_history_not_shared():
    a, b = M.Inventory(), M.Inventory()
    a.add_item("x", "X", 1)
    assert b.history() == [] and a.history() == [("x", "add", 1)]

def test_reservations_not_shared():
    a, b = M.Inventory(), M.Inventory()
    a.add_item("x", "X", 5); b.add_item("x", "X", 5)
    a.reserve("x", 3, "o1")
    assert b.available("x") == 5 and a.available("x") == 2
    b.reserve("x", 1, "o1")

def test_method_semantics_adjust():
    a = M.Inventory()
    a.add_item("x", "X", 5); a.reserve("x", 4, "o")
    assert fails(lambda: a.adjust("x", -2)) and a.adjust("x", -1) == 4

def test_method_release_remove():
    a = M.Inventory()
    a.add_item("x", "X", 5); a.reserve("x", 2, "o")
    assert fails(lambda: a.remove_item("x"))
    assert a.release("o") == 2
    a.remove_item("x")
    assert a.history("x")[-1] == ("x", "remove", 0)

def test_method_value_lowstock():
    a = M.Inventory()
    a.add_item("b", "B", 3, 1.25); a.add_item("a", "A", 10, 0.1); a.reserve("a", 9, "o")
    assert a.total_value() == 4.75 and a.low_stock(2) == ["a"]

def test_method_errors():
    a = M.Inventory()
    a.add_item("x", "X")
    assert fails(lambda: a.add_item("x", "X")) and fails(lambda: a.add_item("y", "Y", -1))
    assert fails(lambda: a.reserve("x", 1, "o"))

def test_release_unknown_keyerror():
    assert fails(lambda: M.Inventory().release("nope"), KeyError)

def test_default_instance_and_reset():
    M.reset()
    M.add_item("k", "K", 2)
    assert isinstance(M.DEFAULT, M.Inventory) and M.DEFAULT.available("k") == 2
    old = M.DEFAULT
    M.reset()
    assert M.DEFAULT is not old and fails(lambda: M.available("k"))

def test_wrappers_match_default():
    M.reset()
    M.add_item("k", "K", 4, 3.0); M.reserve("k", 1, "o"); M.adjust("k", 1)
    assert M.available("k") == 4 and M.total_value() == 15.0
    assert M.history() == M.DEFAULT.history() == [("k", "add", 4), ("k", "reserve", 1), ("k", "adjust", 1)]

def test_wrappers_follow_reset():
    M.reset(); M.add_item("a", "A", 1)
    M.reset(); M.add_item("a", "A", 7)
    assert M.available("a") == 7 and M.low_stock(10) == ["a"]

def test_no_module_level_state_leak():
    a = M.Inventory(); a.add_item("z", "Z", 1)
    M.reset()
    assert fails(lambda: M.available("z"))
