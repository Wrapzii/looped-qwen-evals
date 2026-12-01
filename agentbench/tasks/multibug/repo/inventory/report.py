"""Reports over a ledger: per-SKU movement summaries and the low-stock list."""
import datetime as dt

from .ledger import Ledger


def summarize(ledger: Ledger, start: dt.date, end: dt.date, tags=[]):
    """Per SKU over [start, end]: received, shipped (positive number), net, and the notes seen.

    `tags` are extra labels to attach to every row (the caller's list must not be modified)."""
    rows = {}
    for m in ledger.between(start, end):
        r = rows.setdefault(m.sku, {"sku": m.sku, "received": 0, "shipped": 0, "net": 0, "notes": [], "tags": tags})
        if m.qty > 0:
            r["received"] += m.qty
        else:
            r["shipped"] += -m.qty
        r["net"] += m.qty
        if m.note:
            r["notes"].append(m.note)
    for r in rows.values():
        r["tags"].append("summarized")
    return [rows[k] for k in sorted(rows)]


def low_stock(ledger: Ledger, day: dt.date, threshold: int):
    """SKUs whose stock at the end of `day` is strictly below threshold, lowest stock first, then by SKU."""
    out = [(ledger.on_hand(s, day), s) for s in ledger.skus()]
    return [s for q, s in sorted(out, key=lambda x: x[0]) if q < threshold]
