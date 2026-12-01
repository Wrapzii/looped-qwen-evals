import orderbook as O


def test_trade_at_resting_price():
    b = O.OrderBook()
    b.submit("s1", "sell", 5, 101)
    assert b.submit("b1", "buy", 5, 105) == [("b1", "s1", 101, 5)]

def test_sell_into_bid_resting_price():
    b = O.OrderBook()
    b.submit("b1", "buy", 3, 99)
    assert b.submit("s1", "sell", 3, 90) == [("b1", "s1", 99, 3)]

def test_fifo_within_level():
    b = O.OrderBook()
    b.submit("s1", "sell", 2, 100); b.submit("s2", "sell", 2, 100)
    assert b.submit("b1", "buy", 3, 100) == [("b1", "s1", 100, 2), ("b1", "s2", 100, 1)]

def test_partial_keeps_queue_position():
    b = O.OrderBook()
    b.submit("s1", "sell", 5, 100); b.submit("s2", "sell", 5, 100)
    b.submit("b1", "buy", 2, 100)
    assert b.submit("b2", "buy", 4, 100) == [("b2", "s1", 100, 3), ("b2", "s2", 100, 1)]

def test_walk_levels_then_rest():
    b = O.OrderBook()
    b.submit("s1", "sell", 1, 100); b.submit("s2", "sell", 1, 102); b.submit("s3", "sell", 1, 104)
    t = b.submit("b1", "buy", 5, 103)
    assert t == [("b1", "s1", 100, 1), ("b1", "s2", 102, 1)] and b.best_bid() == 103 and b.best_ask() == 104
    assert b.depth("buy") == [(103, 3)]

def test_market_order_no_rest():
    b = O.OrderBook()
    b.submit("s1", "sell", 2, 100)
    assert b.submit("m", "buy", 5) == [("m", "s1", 100, 2)] and b.best_bid() is None and b.best_ask() is None

def test_empty_levels_removed_after_fill():
    b = O.OrderBook()
    b.submit("s1", "sell", 2, 100); b.submit("s2", "sell", 2, 101)
    b.submit("b1", "buy", 2, 100)
    assert b.best_ask() == 101 and b.depth("sell") == [(101, 2)]

def test_cancel_and_levels():
    b = O.OrderBook()
    b.submit("b1", "buy", 2, 98); b.submit("b2", "buy", 3, 99)
    assert b.cancel("b2") == 3 and b.best_bid() == 98 and b.cancel("b2") == 0 and b.cancel("zz") == 0

def test_cancel_after_partial():
    b = O.OrderBook()
    b.submit("s1", "sell", 5, 100); b.submit("b1", "buy", 2, 100)
    assert b.cancel("s1") == 3 and b.best_ask() is None

def test_depth_ordering():
    b = O.OrderBook()
    for i, p in enumerate([97, 99, 98, 99]):
        b.submit(f"b{i}", "buy", i + 1, p)
    assert b.depth("buy", 2) == [(99, 6), (98, 3)]

def test_validation():
    b = O.OrderBook()
    b.submit("x", "buy", 1, 50)
    for args in [("x", "buy", 1, 49), ("y", "buy", 0, 50), ("z", "sell", 1.5, 50)]:
        try:
            b.submit(*args); assert False, args
        except ValueError:
            pass

def test_filled_id_reusable():
    b = O.OrderBook()
    b.submit("s", "sell", 1, 10); b.submit("b", "buy", 1, 10)
    assert b.submit("s", "sell", 1, 11) == [] and b.best_ask() == 11
