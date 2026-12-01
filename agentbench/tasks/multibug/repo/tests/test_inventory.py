import datetime as dt
import unittest
from decimal import Decimal

from inventory.ledger import Ledger, parse_line
from inventory.pricing import line_total, money
from inventory.report import low_stock, summarize

D = dt.date.fromisoformat
LINES = """2026-03-01,A,+20,opening
2026-03-01,B,+5,opening
2026-03-02,A,-7,order 1001
2026-03-03,C,+40,
2026-03-03,A,-3,order 1002
2026-03-05,B,-5,order 1003
2026-03-06,C,-12,order 1004""".splitlines()


def ledger():
    return Ledger(parse_line(l) for l in LINES)


class TestLedger(unittest.TestCase):
    def test_parse(self):
        m = parse_line("2026-03-03,C,+40,")
        self.assertEqual((m.sku, m.day, m.qty, m.note), ("C", D("2026-03-03"), 40, ""))

    def test_on_hand_end_of_day(self):
        self.assertEqual(ledger().on_hand("A", D("2026-03-02")), 13)

    def test_between_inclusive(self):
        self.assertEqual(len(ledger().between(D("2026-03-03"), D("2026-03-05"))), 3)


class TestPricing(unittest.TestCase):
    def test_money_half_up(self):
        self.assertEqual(money(Decimal("2.675")), Decimal("2.68"))

    def test_small_order(self):
        self.assertEqual(line_total(Decimal("3.10"), 4), Decimal("12.40"))


class TestReport(unittest.TestCase):
    def test_summary(self):
        rows = summarize(ledger(), D("2026-03-01"), D("2026-03-06"))
        a = rows[0]
        self.assertEqual((a["sku"], a["received"], a["shipped"], a["net"]), ("A", 20, 10, 10))

    def test_low_stock(self):
        self.assertEqual(low_stock(ledger(), D("2026-03-06"), 15), ["B", "A"])


if __name__ == "__main__":
    unittest.main()
