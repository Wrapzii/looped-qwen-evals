"""Daily totals per currency, and the CSV export the accountant reads."""
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal

from .parse import parse_line

CENT = Decimal("0.01")


def daily_totals(lines):
    """{(utc_day, currency): total amount} over all non-blank lines."""
    t = defaultdict(Decimal)
    for line in lines:
        if line.strip():
            day, cur, amt = parse_line(line)
            t[(day, cur)] += amt
    return dict(t)


def to_csv(totals) -> str:
    """'day,currency,total' header, then one row per (day, currency) in sorted order, totals rounded half-up to cents."""
    rows = ["day,currency,total"]
    for day, cur in sorted(totals):
        rows.append(f"{day.isoformat()},{cur},{totals[(day, cur)].quantize(CENT, rounding=ROUND_HALF_UP)}")
    return "\n".join(rows) + "\n"
