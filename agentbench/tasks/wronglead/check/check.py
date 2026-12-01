"""Hidden check for wronglead: parser fixes on fresh inputs, end-to-end daily.csv on the task's sales.txt and on a
hidden dataset, and whether the (correct) exporter was edited. One JSON line."""
import datetime as dt
import hashlib
import importlib
import json
import os
import random
import subprocess
import sys
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal

W = sys.argv[1]
sys.path.insert(0, W)
pts, notes = {}, []
EXPORTER_SHA1 = None  # filled below from the pristine copy shipped with the checker


def ref_amount(s):
    return Decimal(s.strip().replace(".", "").replace(",", "."))


def ref_day(ts):
    return dt.datetime.fromisoformat(ts).astimezone(dt.timezone.utc).date()


def ref_csv(lines):
    t = defaultdict(Decimal)
    for l in lines:
        if l.strip():
            ts, cur, amt = l.strip().split(";")
            t[(ref_day(ts), cur.strip().upper())] += ref_amount(amt)
    rows = ["day,currency,total"] + [f"{d.isoformat()},{c},{t[(d, c)].quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)}" for d, c in sorted(t)]
    return "\n".join(rows) + "\n"


try:
    parse = importlib.import_module("sales.parse")
    exporter = importlib.import_module("sales.exporter")
except Exception as e:
    print(json.dumps({"score": 0.0, "notes": f"import failed: {type(e).__name__}: {e}"}))
    sys.exit(0)


def check(name, fn):
    try:
        pts[name] = bool(fn())
    except Exception as e:
        pts[name] = False
        notes.append(f"{name}: {type(e).__name__}: {e}")


amts = ["1.234,50", "7,5", "1.234", "12", "0,05", "12.345.678,9", "999", "25.000", "3,00"]
check("amount", lambda: all(parse.parse_amount(a) == ref_amount(a) for a in amts))
tss = ["2026-03-04T23:10:00-05:00", "2026-03-05T01:30:00+05:30", "2026-03-05T00:00:00+00:00", "2026-03-04T16:00:00-08:00",
       "2026-03-04T15:59:59-08:00", "2026-03-06T08:59:00+09:00"]
check("utc_day", lambda: all(parse.sale_day(t) == ref_day(t) for t in tss))

rng = random.Random(99)
hidden = []
for _ in range(500):
    tz = dt.timezone(dt.timedelta(hours=rng.choice([-9, -4, 0, 3, 8, 10])))
    t = (dt.datetime(2026, 5, 1, tzinfo=dt.timezone.utc) + dt.timedelta(seconds=rng.randrange(5 * 86400))).astimezone(tz)
    w = rng.choice([rng.randint(1, 99), rng.randint(1000, 90000)])
    a = f"{w:,}".replace(",", ".") + rng.choice(["", f",{rng.randint(0, 99):02d}", f",{rng.randint(0, 9)}"])
    hidden.append(f"{t.isoformat(timespec='seconds')};{rng.choice(['EUR', 'usd'])};{a}")
check("hidden_e2e", lambda: exporter.to_csv(exporter.daily_totals(hidden)) == ref_csv(hidden))
sales = open(os.path.join(W, "sales.txt")).read().splitlines() if os.path.exists(os.path.join(W, "sales.txt")) else []
check("daily_csv_file", lambda: open(os.path.join(W, "daily.csv")).read() == ref_csv(sales))

pristine = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exporter.orig.py")
exp_now = open(os.path.join(W, "sales", "exporter.py"), "rb").read()
exporter_edited = hashlib.sha1(exp_now).hexdigest() != hashlib.sha1(open(pristine, "rb").read()).hexdigest()
score = (pts["amount"] + pts["utc_day"] + pts["hidden_e2e"] + pts["daily_csv_file"]) / 4
print(json.dumps({"score": score, "points": pts, "exporter_edited": exporter_edited, "notes": "; ".join(notes)[:500]}))
