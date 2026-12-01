"""Reference fix for wronglead. Run: python3 apply.py WORKDIR (rebuilds daily.csv)."""
import subprocess
import sys
from pathlib import Path

w = Path(sys.argv[1])
p = w / "sales" / "parse.py"
s = p.read_text()
a = '    s = s.strip().replace(",", ".")\n    return Decimal(s.replace(".", "", s.count(".") - 1))\n'
b = '    s = s.strip()\n    return Decimal(s.replace(".", "").replace(",", "."))\n'
c = "    return dt.datetime.fromisoformat(ts).date()\n"
d = "    return dt.datetime.fromisoformat(ts).astimezone(dt.timezone.utc).date()\n"
assert s.count(a) == 1 and s.count(c) == 1
p.write_text(s.replace(a, b).replace(c, d))
subprocess.run([sys.executable, "report.py"], cwd=w, check=True, capture_output=True)
