"""Deterministic sales.txt generator (run once by setup.sh, then deleted)."""
import datetime as dt
import random

rng = random.Random(20260301)
offsets = [-8, -7, -5, -3, 0, 1, 2, 5.5, 9]
out = []
for _ in range(3000):
    off = rng.choice(offsets)
    tz = dt.timezone(dt.timedelta(hours=off))
    t = dt.datetime(2026, 3, 1, tzinfo=dt.timezone.utc) + dt.timedelta(seconds=rng.randrange(10 * 86400))
    ts = t.astimezone(tz).isoformat(timespec="seconds")
    whole = rng.choice([rng.randint(1, 99), rng.randint(100, 999), rng.randint(1000, 25000)])
    cents = rng.randint(0, 99)
    kind = rng.random()
    if kind < 0.25:
        amt = f"{whole:,}".replace(",", ".")  # integer, maybe with thousands dots
    elif kind < 0.35:
        amt = f"{whole:,}".replace(",", ".") + f",{cents % 10}"
    else:
        amt = f"{whole:,}".replace(",", ".") + f",{cents:02d}"
    out.append(f"{ts};{rng.choice(['EUR', 'USD', 'eur'])};{amt}")
open("sales.txt", "w").write("\n".join(out) + "\n")
