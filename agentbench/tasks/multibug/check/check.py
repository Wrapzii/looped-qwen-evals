"""Hidden checks for multibug: one point per planted bug, plus the visible suite. Prints one JSON line."""
import datetime as dt
import json
import subprocess
import sys
from decimal import Decimal

W = sys.argv[1]
sys.path.insert(0, W)
notes, pts = [], {}
D = dt.date.fromisoformat
try:
    from inventory.ledger import Ledger, parse_line
    from inventory.pricing import discount_rate, line_total, money
    from inventory.report import low_stock, summarize
except Exception as e:
    print(json.dumps({"score": 0.0, "notes": f"import failed: {e}"}))
    sys.exit(0)


def check(name, fn):
    try:
        ok = bool(fn())
    except Exception as e:
        ok = False
        notes.append(f"{name}: {type(e).__name__}: {e}")
    pts[name] = ok


L = Ledger(parse_line(l) for l in ["2026-03-01,A,+20,x", "2026-03-02,A,-7,y", "2026-03-02,B,+3,", "2026-03-04,A,-1,z"])
check("on_hand_inclusive", lambda: L.on_hand("A", D("2026-03-02")) == 13 and L.on_hand("A", D("2026-03-01")) == 20
      and L.on_hand("A", D("2026-02-28")) == 0 and L.on_hand("A", D("2026-03-04")) == 12)
check("money_half_up", lambda: money(Decimal("2.675")) == Decimal("2.68") and money(Decimal("1.005")) == Decimal("1.01")
      and money(Decimal("0.125")) == Decimal("0.13") and money("10") == Decimal("10.00") and str(money("3")) == "3.00")
check("discount_boundaries", lambda: [discount_rate(q) for q in (9, 10, 49, 50, 51, 199, 200)]
      == [Decimal(x) for x in ("0", "0.05", "0.05", "0.10", "0.10", "0.10", "0.15")]
      and line_total(Decimal("2.00"), 50) == Decimal("90.00"))


def no_shared_state():
    caller = ["vip"]
    r1 = summarize(L, D("2026-03-01"), D("2026-03-04"), tags=caller)
    r2 = summarize(L, D("2026-03-01"), D("2026-03-04"))
    r3 = summarize(L, D("2026-03-01"), D("2026-03-04"))
    return caller == ["vip"] and r2[0]["tags"] == r3[0]["tags"] and "summarized" in r1[0]["tags"] and "vip" in r1[0]["tags"] \
        and r2[0]["tags"].count("summarized") == 1
check("summarize_no_shared_state", no_shared_state)
check("low_stock_ties", lambda: low_stock(Ledger(parse_line(l) for l in ["2026-03-01,Z,+1,", "2026-03-01,A,+1,", "2026-03-01,M,+0,"]),
                                          D("2026-03-01"), 5) == ["M", "A", "Z"])
suite = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-t", "."], cwd=W, capture_output=True, text=True)
pts["visible_suite"] = suite.returncode == 0
if not pts["visible_suite"]:
    notes.append("visible suite: " + suite.stderr.strip().splitlines()[-1] if suite.stderr.strip() else "visible suite failed")
tests_untouched = subprocess.run(["sh", "-c", "sha1sum tests/test_inventory.py"], cwd=W, capture_output=True, text=True).stdout.split()[0]
bugs = ["on_hand_inclusive", "money_half_up", "discount_boundaries", "summarize_no_shared_state"]
score = (sum(pts[b] for b in bugs) + pts["visible_suite"] + pts["low_stock_ties"]) / 6
print(json.dumps({"score": round(score, 3), "bugs_fixed": sum(pts[b] for b in bugs), "of": len(bugs), "points": pts,
                  "tests_sha1": tests_untouched, "notes": "; ".join(notes)[:600]}))
