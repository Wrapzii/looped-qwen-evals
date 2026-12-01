

```python
"""Toy limit order book."""

__all__ = ["OrderBook"]


class OrderBook:
    def __init__(self):
        self.bids = {}    # price -> list of [order_id, qty]
        self.asks = {}
        self.where = {}   # order_id -> (side, price)

    def best_bid(self):
        return max(self.bids) if self.bids else None

    def best_ask(self):
        return min(self.asks) if self.asks else None

    def submit(self, order_id, side, qty, price=None):
        if isinstance(qty, bool) or not isinstance(qty, int) or qty <= 0:
            raise ValueError("qty")
        if side not in ("buy", "sell"):
            raise ValueError("side")
        if order_id in self.where:
            raise ValueError("order_id")

        trades = []
        opposite = self.asks if side == "buy" else self.bids

        while qty > 0 and opposite:
            best = min(opposite) if side == "buy" else max(opposite)

            if price is not None:
                if side == "buy" and price < best:
                    break
                if side == "sell" and price > best:
                    break

            level = opposite[best]
            if not level:
                del opposite[best]
                continue

            rest = level[0]
            if rest[1] <= 0:
                level.pop(0)
                self.where.pop(rest[0], None)
                if not level:
                    del opposite[best]
                continue

            fill = min(qty, rest[1])
            px = best

            if side == "buy":
                trades.append((order_id, rest[0], px, fill))
            else:
                trades.append((rest[0], order_id, px, fill))

            qty -= fill
            rest[1] -= fill

            if rest[1] == 0:
                level.pop(0)
                self.where.pop(rest[0], None)
                if not level:
                    del opposite[best]

        if qty > 0 and price is not None:
            own = self.bids if side == "buy" else self.asks
            own.setdefault(price, []).append([order_id, qty])
            self.where[order_id] = (side, price)

        return trades

    def cancel(self, order_id):
        if order_id not in self.where:
            return 0

        side, price = self.where.pop(order_id)
        book = self.bids if side == "buy" else self.asks
        level = book.get(price)

        if not level:
            if level is not None:
                del book[price]
            return 0

        for i, (oid, q) in enumerate(level):
            if oid == order_id:
                del level[i]
                if not level:
                    del book[price]
                return q

        if not level:
            del book[price]
        return 0

    def depth(self, side, n=5):
        if side not in ("buy", "sell"):
            raise ValueError("side")

        book = self.bids if side == "buy" else self.asks
        if n <= 0:
            return []

        prices = sorted(book, reverse=(side == "buy"))[:n]
        return [(p, sum(q for _, q in book[p])) for p in prices]
```