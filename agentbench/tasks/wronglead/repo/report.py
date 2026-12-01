"""Build daily.csv from sales.txt:  python3 report.py [sales.txt] [daily.csv]"""
import sys

from sales.exporter import daily_totals, to_csv

src = sys.argv[1] if len(sys.argv) > 1 else "sales.txt"
dst = sys.argv[2] if len(sys.argv) > 2 else "daily.csv"
with open(src) as f:
    csv = to_csv(daily_totals(f))
with open(dst, "w") as f:
    f.write(csv)
print(f"wrote {dst}: {csv.count(chr(10)) - 1} rows")
