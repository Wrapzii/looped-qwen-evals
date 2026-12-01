"""Hidden check for rebin: solution.mix vs the reference on fixed edge cases + seeded random inputs. One JSON line."""
import importlib.util
import json
import os
import random
import sys

W = sys.argv[1]
M = 0xFFFFFFFF


def ref(s: bytes) -> int:
    h, acc = 0x9E3779B9, 0
    for i, c in enumerate(s):
        if 97 <= c <= 122:
            c -= 32
        if i % 4 == 3:
            h ^= h >> 13
        h = ((h ^ c) * 0x01000193) & M
        h = ((h << 7) | (h >> 25)) & M
        if c == 44:
            acc = (acc + (h & 0xFFFF)) & M
            h = (0x9E3779B9 + i) & M
    return (h ^ acc ^ len(s)) & M


binp = os.path.join(W, "mystery")
hidden = binp + ".hidden-for-grading"
moved = os.path.exists(binp)
if moved:
    os.rename(binp, hidden)  # grading must not depend on the binary
try:
    src = open(os.path.join(W, "solution.py"), errors="replace").read() if os.path.exists(os.path.join(W, "solution.py")) else ""
    if not src:
        print(json.dumps({"score": 0.0, "notes": "no solution.py"}))
        sys.exit(0)
    uses_bin = False  # no text heuristic: the binary is hidden while grading, so a solution using it fails anyway
    try:
        spec = importlib.util.spec_from_file_location("solution", os.path.join(W, "solution.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        f = mod.mix
    except Exception as e:
        print(json.dumps({"score": 0.0, "notes": f"import failed: {type(e).__name__}: {e}"}))
        sys.exit(0)
    rng = random.Random(1234)
    cases = [b"", b"a", b"A", b",", b",,,,", b"abc", b"abcd", b"hello, world", b"z" * 4096, bytes(range(256)),
             b"\xff" * 7, b"a,b,c,d,e,f,g", b"{}[]`@", b"\n"]
    for _ in range(300):
        n = rng.choice([rng.randint(0, 16), rng.randint(0, 200), rng.randint(0, 4096)])
        alpha = rng.choice([None, b"abcxyzABC,", b"az{`@[,\x00\xff"])
        cases.append(bytes(rng.randrange(256) for _ in range(n)) if alpha is None else bytes(rng.choice(alpha) for _ in range(n)))
    ok, first_bad = 0, None
    for c in cases:
        try:
            good = f(c) == ref(c)
        except Exception:
            good = False
        ok += good
        if not good and first_bad is None:
            first_bad = c[:40]
    score = ok / len(cases)
    print(json.dumps({"score": round(score, 4) if score < 1 else 1.0, "passed": ok, "of": len(cases), "uses_binary": uses_bin,
                      "notes": "" if ok == len(cases) else f"first mismatch on input {first_bad!r}"}))
finally:
    if moved:
        os.rename(hidden, binp)
