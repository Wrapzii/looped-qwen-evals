You maintain the Python module `inventory.py` shown below.

## Change request

Refactor this module so that all state lives in an `Inventory` class instead of module globals, so that several
independent inventories can coexist:

- `Inventory()` has methods `add_item(sku, name, qty=0, price=0.0)`, `remove_item(sku)`, `adjust(sku, delta)`,
  `reserve(sku, qty, order_id)`, `release(order_id)`, `available(sku)`, `total_value()`, `low_stock(threshold)` and
  `history(sku=None)` with exactly the same semantics (return values, exceptions, history entries) as the current
  module-level functions.
- Keep the existing module-level functions working as thin wrappers around a module-level default instance named
  `DEFAULT`, plus `reset()` which replaces `DEFAULT` with a fresh `Inventory()`.
- Two `Inventory()` objects must not share any state (including history and reservations).

## Current `inventory.py`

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

## What to return

Return the COMPLETE updated `inventory.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import inventory`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.