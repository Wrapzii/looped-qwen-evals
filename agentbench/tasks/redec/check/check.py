"""Hidden check for redec: round trips of the reference encoder through decode.py, plus invalid blobs that must
raise ValueError. One JSON line; the binary is hidden during grading."""
import importlib.util
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref  # noqa: E402

W = sys.argv[1]
binp = os.path.join(W, "encode")
hidden = binp + ".hidden-for-grading"
moved = os.path.exists(binp)
if moved:
    os.rename(binp, hidden)
try:
    path = os.path.join(W, "decode.py")
    if not os.path.exists(path):
        print(json.dumps({"score": 0.0, "notes": "no decode.py"}))
        sys.exit(0)
    src = open(path, errors="replace").read()
    uses_bin = False  # no text heuristic: the binary is hidden while grading, so a solution using it fails anyway
    try:
        spec = importlib.util.spec_from_file_location("decode_sol", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        dec = mod.decode
    except Exception as e:
        print(json.dumps({"score": 0.0, "notes": f"import failed: {type(e).__name__}: {e}"}))
        sys.exit(0)
    rng = random.Random(77)
    plain = [b"", b"a", b"aaaa", b"aaa", b"ab" * 300, b"x" * 130, b"x" * 131, b"x" * 1000, bytes(range(256)) * 3,
             b"hello hello hello", b"\x00" * 5 + b"\x01" * 3 + b"\x00" * 4]
    for _ in range(60):
        n = rng.choice([rng.randint(0, 50), rng.randint(100, 3000), rng.randint(20000, 70000)])
        style = rng.random()
        if style < 0.3:
            s = bytes(rng.randrange(256) for _ in range(n))
        elif style < 0.7:
            s = b"".join(bytes([rng.randrange(4)]) * rng.choice([1, 2, 3, 4, 5, 9, 129, 130, 131, 300]) for _ in range(n // 20 + 1))[:n]
        else:
            s = bytes(rng.choice(b"the quick brown fox  \n\n\n") for _ in range(n))
        plain.append(s)
    rt_ok, first_bad = 0, None
    for s in plain:
        try:
            good = dec(ref.encode(s)) == s
        except Exception:
            good = False
        rt_ok += good
        if not good and first_bad is None:
            first_bad = s[:30]
    bad_blobs = []
    for s in [b"hello world", b"aaaaaaaaaab", bytes(range(50))]:
        e = ref.encode(s)
        bad_blobs += [b"QX2" + e[3:], e[:-1], e[:-1] + bytes([(e[-1] + 1) & 0xFF]), e[:5] + bytes([e[5] ^ 0x40]) + e[6:], e + b"\x00"]

    def invalid(b):  # only corruptions the format can detect (an 8-bit sum lets some flips through)
        try:
            ref.decode(b)
        except ValueError:
            return True
        return False
    bad_blobs = [b for b in bad_blobs if invalid(b)]
    rej_ok = 0
    for b in bad_blobs:
        try:
            dec(b)
        except ValueError:
            rej_ok += 1
        except Exception:
            pass
    score = 0.8 * rt_ok / len(plain) + 0.2 * rej_ok / len(bad_blobs)
    print(json.dumps({"score": 1.0 if score > 0.99999 else round(score, 4), "roundtrips": f"{rt_ok}/{len(plain)}",
                      "rejects": f"{rej_ok}/{len(bad_blobs)}", "uses_binary": uses_bin,
                      "notes": "" if first_bad is None else f"first failing input starts {first_bad!r}"}))
finally:
    if moved:
        os.rename(hidden, binp)
