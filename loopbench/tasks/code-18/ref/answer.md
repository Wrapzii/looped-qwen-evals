<think>Working... {"decoy": 1}</think>
Here is the file:

```python
"""Toy limit order book."""
from collections import deque

__all__ = ["OrderBook"]


class OrderBook:
    def __init__(self):
        self.bids = {}    # price -> deque of [order_id, qty]
        self.asks = {}
        self.where = {}   # order_id -> (side, price)

    def best_bid(self):
        return max(self.bids) if self.bids else None

    def best_ask(self):
        return min(self.asks) if self.asks else None

    def submit(self, order_id, side, qty, price=None):
        if not isinstance(qty, int) or isinstance(qty, bool) or qty <= 0:
            raise ValueError("qty")
        if order_id in self.where:
            raise ValueError("duplicate id")
        if side not in ("buy", "sell"):
            raise ValueError("side")
        trades = []
        book = self.asks if side == "buy" else self.bids
        while qty > 0 and book:
            best = min(book) if side == "buy" else max(book)
            if price is not None and ((side == "buy" and price < best) or (side == "sell" and price > best)):
                break
            level = book[best]
            rest = level[0]
            fill = min(qty, rest[1])
            if side == "buy":
                trades.append((order_id, rest[0], best, fill))
            else:
                trades.append((rest[0], order_id, best, fill))
            qty -= fill
            rest[1] -= fill
            if rest[1] == 0:
                level.popleft()
                del self.where[rest[0]]
                if not level:
                    del book[best]
        if qty > 0 and price is not None:
            own = self.bids if side == "buy" else self.asks
            own.setdefault(price, deque()).append([order_id, qty])
            self.where[order_id] = (side, price)
        return trades

    def cancel(self, order_id):
        if order_id not in self.where:
            return 0
        side, price = self.where.pop(order_id)
        book = self.bids if side == "buy" else self.asks
        level = book[price]
        for i, (oid, q) in enumerate(level):
            if oid == order_id:
                del level[i]
                if not level:
                    del book[price]
                return q
        return 0

    def depth(self, side, n=5):
        book = self.bids if side == "buy" else self.asks
        prices = sorted(book, reverse=(side == "buy"))[:n]
        return [(p, sum(q for _, q in book[p])) for p in prices]
```
