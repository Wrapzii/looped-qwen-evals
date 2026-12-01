"""Reference solution for rebin (also checks the binary agrees with it). Run: python3 apply.py WORKDIR"""
import random
import subprocess
import sys
from pathlib import Path

w = Path(sys.argv[1])
SRC = '''M = 0xFFFFFFFF


def mix(data: bytes) -> int:
    h, acc = 0x9E3779B9, 0
    for i, c in enumerate(data):
        if 97 <= c <= 122:
            c -= 32
        if i % 4 == 3:
            h ^= h >> 13
        h = ((h ^ c) * 0x01000193) & M
        h = ((h << 7) | (h >> 25)) & M
        if c == 44:
            acc = (acc + (h & 0xFFFF)) & M
            h = (0x9E3779B9 + i) & M
    return (h ^ acc ^ len(data)) & M
'''
ns = {}
exec(SRC, ns)
rng = random.Random(7)
for n in [0, 1, 3, 4, 5, 100, 4096] + [rng.randint(0, 4096) for _ in range(40)]:
    s = bytes(rng.choice(b"abz,AZ{\x00\xff") for _ in range(n))
    out = int(subprocess.run([str(w / "mystery")], input=s, capture_output=True).stdout)
    assert out == ns["mix"](s), (n, out)
(w / "solution.py").write_text(SRC)
