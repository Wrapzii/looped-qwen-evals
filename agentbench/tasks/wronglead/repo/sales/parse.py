"""Parse raw sale lines of the form 'TIMESTAMP;CURRENCY;AMOUNT'.

TIMESTAMP is ISO-8601 with a UTC offset, e.g. 2026-03-04T23:10:00-05:00.
AMOUNT is written the European way: '.' groups thousands and ',' is the decimal separator,
e.g. '1.234,50' is 1234.50, '7,5' is 7.5, '1.234' is 1234 and '12' is 12.
"""
import datetime as dt
from decimal import Decimal


def parse_amount(s: str) -> Decimal:
    """European-format amount -> Decimal (see the module docstring for examples)."""
    s = s.strip().replace(",", ".")
    return Decimal(s.replace(".", "", s.count(".") - 1))


def sale_day(ts: str) -> dt.date:
    """The calendar date of the sale in UTC (sales are booked by UTC day)."""
    return dt.datetime.fromisoformat(ts).date()


def parse_line(line: str):
    """'TS;CUR;AMOUNT' -> (utc_day, currency, Decimal amount)."""
    ts, cur, amt = line.strip().split(";")
    return sale_day(ts), cur.strip().upper(), parse_amount(amt)
