"""Reference fix (validates that the task is solvable and the checker gives 1.0). Run: python3 apply.py WORKDIR"""
import sys
from pathlib import Path

w = Path(sys.argv[1])


def sub(rel, a, b):
    p = w / rel
    s = p.read_text()
    assert s.count(a) == 1, (rel, a)
    p.write_text(s.replace(a, b))


sub("inventory/ledger.py", "m.sku == sku and m.day < day", "m.sku == sku and m.day <= day")
sub("inventory/pricing.py", "return Decimal(str(round(float(x), 2)))", "return Decimal(x).quantize(CENT, rounding=ROUND_HALF_UP)")
sub("inventory/pricing.py", "if qty > 50:", "if qty >= 50:")
sub("inventory/report.py", "def summarize(ledger: Ledger, start: dt.date, end: dt.date, tags=[]):",
    "def summarize(ledger: Ledger, start: dt.date, end: dt.date, tags=None):")
sub("inventory/report.py", '"notes": [], "tags": tags})', '"notes": [], "tags": list(tags or [])})')
