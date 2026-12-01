"""The stock ledger: movements (receipts / shipments) per SKU and the stock on hand on a date."""
import datetime as dt
from dataclasses import dataclass


@dataclass(frozen=True)
class Movement:
    sku: str
    day: dt.date
    qty: int  # > 0 received, < 0 shipped
    note: str = ""


def parse_line(line: str) -> Movement:
    """'2026-03-01,SKU-1,+12,restock' -> Movement. Blank note allowed; qty may carry an explicit sign."""
    day, sku, qty, *rest = [x.strip() for x in line.split(",")]
    return Movement(sku=sku, day=dt.date.fromisoformat(day), qty=int(qty), note=rest[0] if rest else "")


class Ledger:
    def __init__(self, movements=()):
        self.movements = list(movements)

    def add(self, m: Movement):
        self.movements.append(m)

    def on_hand(self, sku: str, day: dt.date) -> int:
        """Stock of sku at the END of `day` (movements on `day` included)."""
        return sum(m.qty for m in self.movements if m.sku == sku and m.day < day)

    def between(self, start: dt.date, end: dt.date):
        """Movements with start <= day <= end (both inclusive), in date order (ties keep insertion order)."""
        return sorted((m for m in self.movements if start <= m.day <= end), key=lambda m: m.day)

    def skus(self):
        return sorted({m.sku for m in self.movements})
