

```python
"""Semantic version parsing and comparison."""
import functools
import re

__all__ = ["Version", "parse", "satisfies"]

_RE = re.compile(
    r"^(\d+)\.(\d+)\.(\d+)"
    r"(?:-([0-9A-Za-z.-]+))?"
    r"(?:\+([0-9A-Za-z.-]+))?$"
)


def _validate_prerelease_ids(ids):
    for ident in ids:
        if not ident:
            raise ValueError("empty prerelease identifier")
        if ident.isdigit() and len(ident) > 1 and ident[0] == "0":
            raise ValueError(f"leading zero in numeric prerelease identifier {ident!r}")


def _validate_build_ids(ids):
    for ident in ids:
        if not ident:
            raise ValueError("empty build metadata identifier")


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch, prerelease=None, build=None):
        self.major, self.minor, self.patch = major, minor, patch
        self.prerelease = tuple(prerelease) if prerelease else ()
        self.build = build

    def _key(self):
        # Empty prerelease (release) sorts after any non-empty prerelease.
        # Use (0,) for release, (1, ids...) for prerelease so release > prerelease.
        if self.prerelease:
            pre_key = (1, self.prerelease)
        else:
            pre_key = (0,)
        return (self.major, self.minor, self.patch, pre_key)

    def __eq__(self, other):
        if not isinstance(other, Version):
            return NotImplemented
        return self._key() == other._key()

    def __lt__(self, other):
        if not isinstance(other, Version):
            return NotImplemented
        return self._key() < other._key()

    def __hash__(self):
        return hash(self._key())

    def __str__(self):
        s = f"{self.major}.{self.minor}.{self.patch}"
        if self.prerelease:
            s += "-" + ".".join(self.prerelease)
        if self.build:
            s += "+" + self.build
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
    major, minor, patch = int(m.group(1)), int(m.group(2)), int(m.group(3))
    # Reject leading zeros in major/minor/patch
    for raw, val in [(m.group(1), major), (m.group(2), minor), (m.group(3), patch)]:
        if len(raw) > 1 and raw[0] == "0":
            raise ValueError(f"leading zero in numeric identifier {raw!r}")
    prerelease = m.group(4)
    build = m.group(5)
    pre_ids = tuple(prerelease.split(".")) if prerelease else ()
    _validate_prerelease_ids(pre_ids)
    if build is not None:
        _validate_build_ids(build.split("."))
    return Version(major, minor, patch, pre_ids, build)


def _cmp_prerelease_ids(a, b):
    """Compare two prerelease identifier tuples per SemVer 2.0 precedence."""
    for ia, ib in zip(a, b):
        a_num = ia.isdigit()
        b_num = ib.isdigit()
        if a_num and b_num:
            ia_i, ib_i = int(ia), int(ib)
            if ia_i != ib_i:
                return -1 if ia_i < ib_i else 1
        elif a_num and not b_num:
            return -1  # numeric < alphanumeric
        elif not a_num and b_num:
            return 1
        else:
            if ia != ib:
                return -1 if ia < ib else 1
    if len(a) != len(b):
        return -1 if len(a) < len(b) else 1
    return 0


def _expand_comparator(op, v):
    """Expand a single comparator into a list of (op, Version) constraints."""
    if op == "^":
        lower = (">=", v)
        if v.major > 0:
            upper = ("<", Version(v.major + 1, 0, 0))
        elif v.minor > 0:
            upper = ("<", Version(0, v.minor + 1, 0))
        else:
            upper = ("<", Version(0, 0, v.patch + 1))
        return [lower, upper]
    elif op == "~":
        lower = (">=", v)
        upper = ("<", Version(v.major, v.minor + 1, 0))
        return [lower, upper]
    else:
        return [(op, v)]


def satisfies(version_str, range_str):
    v = parse(version_str)
    # Split on || for OR alternatives
    alternatives = range_str.split("||")
    for alt in alternatives:
        # Split on whitespace for AND comparators
        tokens = alt.split()
        if not tokens:
            continue
        # Expand all comparators
        constraints = []
        has_prerelease_same_triplet = False
        for tok in tokens:
            # Determine operator
            if tok.startswith(">="):
                op, vs = ">=", tok[2:]
            elif tok.startswith("<="):
                op, vs = "<=", tok[2:]
            elif tok.startswith(">"):
                op, vs = ">", tok[1:]
            elif tok.startswith("<"):
                op, vs = "<", tok[1:]
            elif tok.startswith("^"):
                op, vs = "^", tok[1:]
            elif tok.startswith("~"):
                op, vs = "~", tok[1:]
            elif tok.startswith("="):
                op, vs = "=", tok[1:]
            else:
                op, vs = "=", tok
            cv = parse(vs)
            constraints.extend(_expand_comparator(op, cv))
            # Check prerelease rule: comparator names a version with same
            # major.minor.patch that also has a prerelease
            if cv.prerelease and (cv.major, cv.minor, cv.patch) == (v.major, v.minor, v.patch):
                has_prerelease_same_triplet = True

        # Prerelease rule: if v has a prerelease, it only satisfies if
        # some comparator in this AND-set names a version with the same
        # major.minor.patch that also has a prerelease.
        if v.prerelease and not has_prerelease_same_triplet:
            continue

        # Check all constraints
        ok = True
        for op, cv in constraints:
            if op == "=" and v != cv:
                ok = False
                break
            elif op == ">" and not (v > cv):
                ok = False
                break
            elif op == ">=" and not (v >= cv):
                ok = False
                break
            elif op == "<" and not (v < cv):
                ok = False
                break
            elif op == "<=" and not (v <= cv):
                ok = False
                break
        if ok:
            return True
    return False
```