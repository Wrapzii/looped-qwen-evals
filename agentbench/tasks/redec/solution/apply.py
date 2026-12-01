"""Reference solution for redec: checks the binary against the reference encoder, then writes decode.py.
Run: python3 apply.py WORKDIR"""
import inspect
import random
import subprocess
import sys
from pathlib import Path

w = Path(sys.argv[1])
sys.path.insert(0, "/check")  # validate.py mounts the task's check/ there
import ref  # noqa: E402

rng = random.Random(5)
for n in [0, 1, 3, 4, 129, 130, 131, 500, 5000]:
    for style in range(3):
        s = (bytes(rng.randrange(256) for _ in range(n)) if style == 0 else
             b"".join(bytes([rng.randrange(3)]) * rng.choice([1, 2, 3, 4, 130, 131]) for _ in range(n))[:n] if style == 1 else
             bytes(rng.choice(b"ab ") for _ in range(n)))
        got = subprocess.run([str(w / "encode")], input=s, capture_output=True).stdout
        assert got == ref.encode(s), (n, style)
        assert ref.decode(got) == s
(w / "decode.py").write_text(inspect.getsource(ref.decode))
