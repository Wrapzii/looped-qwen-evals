<think>Working... {"decoy": 1}</think>
Here is the file:

```python
"""Semantic version parsing and comparison (SemVer 2.0) + ranges."""
import functools
import re

__all__ = ["Version", "parse", "satisfies"]

_NUM = r"(0|[1-9]\d*)"
_ID = r"(?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*)"
_RE = re.compile(rf"^{_NUM}\.{_NUM}\.{_NUM}(?:-({_ID}(?:\.{_ID})*))?(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$")


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch, pre=(), build=()):
        self.major, self.minor, self.patch = major, minor, patch
        self.pre, self.build = tuple(pre), tuple(build)

    def _key(self):
        if not self.pre:
            pk = (1,)
        else:
            pk = (0,) + tuple((0, int(p), "") if p.isdigit() else (1, 0, p) for p in self.pre)
        return (self.major, self.minor, self.patch, pk)

    def __eq__(self, other):
        return self._key() == other._key()

    def __lt__(self, other):
        a, b = self._key(), other._key()
        if a[:3] != b[:3]:
            return a[:3] < b[:3]
        pa, pb = a[3], b[3]
        if pa[0] != pb[0]:
            return pa[0] < pb[0]
        return pa[1:] < pb[1:]

    def __hash__(self):
        return hash(self._key())

    def __str__(self):
        s = f"{self.major}.{self.minor}.{self.patch}"
        if self.pre:
            s += "-" + ".".join(self.pre)
        if self.build:
            s += "+" + ".".join(self.build)
        return s

    def __repr__(self):
        return f"Version({str(self)!r})"

    def bump(self, part):
        if part == "major":
            return Version(self.major + 1, 0, 0)
        if part == "minor":
            return Version(self.major, self.minor + 1, 0)
        if part == "patch":
            return Version(self.major, self.minor, self.patch + 1)
        raise ValueError(part)


def parse(s):
    m = _RE.match(s.strip())
    if not m:
        raise ValueError(f"invalid version {s!r}")
    a, b, c, pre, build = m.groups()
    return Version(int(a), int(b), int(c), pre.split(".") if pre else (), build.split(".") if build else ())


def _comparators(tok):
    for op in (">=", "<=", ">", "<", "=", "^", "~"):
        if tok.startswith(op):
            v = parse(tok[len(op):])
            break
    else:
        op, v = "=", parse(tok)
    if op == "^":
        if v.major:
            hi = Version(v.major + 1, 0, 0, ("0",))
        elif v.minor:
            hi = Version(0, v.minor + 1, 0, ("0",))
        else:
            hi = Version(0, 0, v.patch + 1, ("0",))
        return [(">=", v), ("<", hi)], v
    if op == "~":
        return [(">=", v), ("<", Version(v.major, v.minor + 1, 0, ("0",)))], v
    return [(op, v)], v


def _test(op, a, b):
    return {"=": a == b, ">": a > b, ">=": a >= b, "<": a < b, "<=": a <= b}[op]


def satisfies(version, rng):
    v = parse(version)
    for alt in rng.split("||"):
        toks = alt.split()
        if not toks:
            continue
        comps, named = [], []
        for t in toks:
            c, base = _comparators(t)
            comps.extend(c)
            named.append(base)
        if not all(_test(op, v, b) for op, b in comps):
            continue
        if v.pre and not any(n.pre and (n.major, n.minor, n.patch) == (v.major, v.minor, v.patch) for n in named):
            continue
        return True
    return False
```
