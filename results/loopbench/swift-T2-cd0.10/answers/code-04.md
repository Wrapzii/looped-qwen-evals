

```python
"""Inventory bookkeeping (class-based state)."""

__all__ = ["Inventory", "InventoryError", "add_item", "remove_item", "adjust", "reserve", "release",
           "available", "total_value", "low_stock", "history", "reset"]


class InventoryError(Exception):
    pass


class Inventory:
    """A single inventory with its own items, reservations, and history."""

    def __init__(self):
        self._items = {}          # sku -> {"name", "qty", "price"}
        self._reservations = {}   # order_id -> (sku, qty)
        self._history = []        # (sku, action, amount)

    def _get(self, sku):
        try:
            return self._items[sku]
        except KeyError:
            raise InventoryError(f"unknown sku {sku}") from None

    def _reserved(self, sku):
        return sum(q for s, q in self._reservations.values() if s == sku)

    def add_item(self, sku, name, qty=0, price=0.0):
        if sku in self._items:
            raise InventoryError(f"duplicate sku {sku}")
        if qty < 0 or price < 0:
            raise InventoryError("negative qty/price")
        self._items[sku] = {"name": name, "qty": qty, "price": float(price)}
        self._history.append((sku, "add", qty))

    def remove_item(self, sku):
        self._get(sku)
        if any(s == sku for s, _ in self._reservations.values()):
            raise InventoryError(f"{sku} has reservations")
        del self._items[sku]
        self._history.append((sku, "remove", 0))

    def available(self, sku):
        return self._get(sku)["qty"] - self._reserved(sku)

    def adjust(self, sku, delta):
        it = self._get(sku)
        if it["qty"] + delta < self._reserved(sku):
            raise InventoryError("would drop below reserved quantity")
        it["qty"] += delta
        self._history.append((sku, "adjust", delta))
        return it["qty"]

    def reserve(self, sku, qty, order_id):
        if order_id in self._reservations:
            raise InventoryError(f"order {order_id} already reserved")
        if qty <= 0 or qty > self.available(sku):
            raise InventoryError("cannot reserve")
        self._reservations[order_id] = (sku, qty)
        self._history.append((sku, "reserve", qty))

    def release(self, order_id):
        sku, qty = self._reservations.pop(order_id)
        self._history.append((sku, "release", qty))
        return qty

    def total_value(self):
        return round(sum(it["qty"] * it["price"] for it in self._items.values()), 2)

    def low_stock(self, threshold):
        return sorted(s for s in self._items if self.available(s) < threshold)

    def history(self, sku=None):
        return [h for h in self._history if sku is None or h[0] == sku]


# ---------------------------------------------------------------------------
# Module-level default instance and thin wrapper functions
# ---------------------------------------------------------------------------

DEFAULT = Inventory()


def reset():
    global DEFAULT
    DEFAULT = Inventory()


def add_item(sku, name, qty=0, price=0.0):
    DEFAULT.add_item(sku, name, qty, price)


def remove_item(sku):
    DEFAULT.remove_item(sku)


def adjust(sku, delta):
    return DEFAULT.adjust(sku, delta)


def reserve(sku, qty, order_id):
    DEFAULT.reserve(sku, qty, order_id)


def release(order_id):
    return DEFAULT.release(order_id)


def available(sku):
    return DEFAULT.available(sku)


def total_value():
    return DEFAULT.total_value()


def low_stock(threshold):
    return DEFAULT.low_stock(threshold)


def history(sku=None):
    return DEFAULT.history(sku)
```