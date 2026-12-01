You maintain the Python module `orderbook.py` shown below.

## Change request

The matching engine has bugs; required behaviour (hidden tests):

- An incoming order matches against the best opposite price levels while prices cross (buy price >= ask, sell price
  <= bid). Trades execute at the RESTING order's price.
- Within a price level, resting orders fill in arrival order (FIFO).
- Partial fills: the resting order keeps its remaining quantity and its queue position; an incoming order's
  unfilled remainder rests on the book at its limit price (market orders, `price=None`, never rest: the remainder is
  dropped).
- `submit` returns the list of trades `(buy_id, sell_id, price, qty)` in execution order.
- `cancel(order_id)` removes a resting order and returns its remaining qty (0 if unknown/filled); empty price levels
  must disappear so `best_bid()` / `best_ask()` (None when empty) and `depth()` stay right.
- `depth(side, n)` returns up to n `(price, total_qty)` levels from best to worse.
- Order ids are unique; resubmitting a live id raises ValueError; qty must be a positive int.

## Current `orderbook.py`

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
        if qty <= 0:
            raise ValueError("qty")
        trades = []
        book = self.asks if side == "buy" else self.bids
        while qty > 0 and book:
            best = min(book) if side == "buy" else max(book)
            if price is not None and ((side == "buy" and price < best) or (side == "sell" and price > best)):
                break
            level = book[best]
            rest = level[-1]
            fill = min(qty, rest[1])
            px = price if price is not None else best
            if side == "buy":
                trades.append((order_id, rest[0], px, fill))
            else:
                trades.append((rest[0], order_id, px, fill))
            qty -= fill
            rest[1] -= fill
            if rest[1] == 0:
                level.pop()
                del self.where[rest[0]]
        if qty > 0 and price is not None:
            own = self.bids if side == "buy" else self.asks
            own.setdefault(price, []).append([order_id, qty])
            self.where[order_id] = (side, price)
        return trades

    def cancel(self, order_id):
        if order_id not in self.where:
            return 0
        side, price = self.where.pop(order_id)
        level = (self.bids if side == "buy" else self.asks)[price]
        for i, (oid, q) in enumerate(level):
            if oid == order_id:
                del level[i]
                return q
        return 0

    def depth(self, side, n=5):
        book = self.bids if side == "buy" else self.asks
        prices = sorted(book, reverse=(side == "buy"))[:n]
        return [(p, sum(q for _, q in book[p])) for p in prices]
```

## What to return

Return the COMPLETE updated `orderbook.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import orderbook`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.