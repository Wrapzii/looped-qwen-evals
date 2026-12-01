```python
"""Inventory bookkeeping (module-level state)."""

__all__ = ["InventoryError", "add_item", "remove_item", "adjust", "reserve", "release", "available",
           "total_value", "low_stock", "history", "reset"]

_items = {}          # sku -> {"name", "qty", "price"}
_reservations = {}   # order_id -> (sku, qty)
_history = []        # (sku, action, amount)


class InventoryError(Exception):
    pass


def reset():
    _items.clear()
    _reservations.clear()
    _history.clear()


def add_item(sku, name, qty=0, price=0.0):
    if sku in _items:
        raise InventoryError(f"duplicate sku {sku}")
    if qty < 0 or price < 0:
        raise InventoryError("negative qty/price")
    _items[sku] = {"name": name, "qty": qty, "price": float(price)}
    _history.append((sku, "add", qty))


def remove_item(sku):
    _get(sku)
    if any(s == sku for s, _ in _reservations.values()):
        raise InventoryError(f"{sku} has reservations")
    del _items[sku]
    _history.append((sku, "remove", 0))


def _get(sku):
    try:
        return _items[sku]
    except KeyError:
        raise InventoryError(f"unknown sku {sku}") from None


def _reserved(sku):
    return sum(q for s, q in _reservations.values() if s == sku)


def available(sku):
    return _get(sku)["qty"] - _reserved(sku)


def adjust(sku, delta):
    it = _get(sku)
    if it["qty"] + delta < _reserved(sku):
        raise InventoryError("would drop below reserved quantity")
    it["qty"] += delta
    _history.append((sku, "adjust", delta))
    return it["qty"]


def reserve(sku, qty, order_id):
    if order_id in _reservations:
        raise InventoryError(f"order {order_id} already reserved")
    if qty <= 0 or qty > available(sku):
        raise InventoryError("cannot reserve")
    _reservations[order_id] = (sku, qty)
    _history.append((sku, "reserve", qty))


def release(order_id):
    sku, qty = _reservations.pop(order_id)
    _history.append((sku, "release", qty))
    return qty


def total_value():
    return round(sum(it["qty"] * it["price"] for it in _items.values()), 2)


def low_stock(threshold):
    return sorted(s for s in _items if available(s) < threshold)


def history(sku=None):
    return [h for h in _history if sku is None or h[0] == sku]
```
