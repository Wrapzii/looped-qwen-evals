

```python
"""Semantic version parsing, comparison, and range matching."""
import functools
import re

__all__ = ["Version", "parse", "satisfies"]

_SEMVER_RE = re.compile(
    r"^(?P<major>0|[1-9]\d*)\."
    r"(?P<minor>0|[1-9]\d*)\."
    r"(?P<patch>0|[1-9]\d*)"
    r"(?:-(?P<prerelease>[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+(?P<build>[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)


def _validate_prerelease(prerelease):
    if prerelease is None:
        return
    for ident in prerelease.split("."):
        if not ident:
            raise ValueError("empty prerelease identifier")
        if ident.isdigit() and len(ident) > 1 and ident[0] == "0":
            raise ValueError(f"leading zeros in numeric prerelease identifier {ident!r}")


def _validate_build(build):
    if build is None:
        return
    for ident in build.split("."):
        if not ident:
            raise ValueError("empty build identifier")


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch, prerelease=None, build=None):
        self.major, self.minor, self.patch = major, minor, patch
        self.prerelease = prerelease
        self.build = build

    def _key(self):
        if self.prerelease is None:
            return (self.major, self.minor, self.patch, 1)
        return (self.major, self.minor, self.patch, 0, self.prerelease)

    def _prerelease_key(self):
        if self.prerelease is None:
            return None
        key = []
        for ident in self.prerelease.split("."):
            if ident.isdigit():
                key.append((0, int(ident), ""))
            else:
                key.append((1, 0, ident))
        return tuple(key)

    def __eq__(self, other):
        if not isinstance(other, Version):
            return NotImplemented
        return (
            self.major == other.major
            and self.minor == other.minor
            and self.patch == other.patch
            and self.prerelease == other.prerelease
        )

    def __lt__(self, other):
        if not isinstance(other, Version):
            return NotImplemented
        if (self.major, self.minor, self.patch) != (other.major, other.minor, other.patch):
            return (self.major, self.minor, self.patch) < (other.major, other.minor, other.patch)
        if self.prerelease is None and other.prerelease is None:
            return False
        if self.prerelease is None:
            return False
        if other.prerelease is None:
            return True
        a = self._prerelease_key()
        b = other._prerelease_key()
        for x, y in zip(a, b):
            if x != y:
                return x < y
        return len(a) < len(b)

    def __hash__(self):
        return hash((self.major, self.minor, self.patch, self.prerelease))

    def __str__(self):
        s = f"{self.major}.{self.minor}.{self.patch}"
        if self.prerelease is not None:
            s += f"-{self.prerelease}"
        if self.build is not None:
            s += f"+{self.build}"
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
    m = _SEMVER_RE.match(s.strip())
    if not m:
        raise ValueError(f"invalid version {s!r}")
    _validate_prerelease(m.group("prerelease"))
    _validate_build(m.group("build"))
    return Version(
        int(m.group("major")),
        int(m.group("minor")),
        int(m.group("patch")),
        m.group("prerelease"),
        m.group("build"),
    )


def _cmp_op(op, v, target):
    if op == "=":
        return v == target
    if op == ">":
        return v > target
    if op == ">=":
        return v >= target
    if op == "<":
        return v < target
    if op == "<=":
        return v <= target
    raise ValueError(f"unknown comparator {op!r}")


def _caret_bounds(v):
    lo = v
    if v.major > 0:
        hi = Version(v.major + 1, 0, 0)
    elif v.minor > 0:
        hi = Version(v.major, v.minor + 1, 0)
    else:
        hi = Version(v.major, v.minor, v.patch + 1)
    return lo, hi


def _tilde_bounds(v):
    return v, Version(v.major, v.minor + 1, 0)


def _and_set_ok(v, comparators):
    if v.prerelease is None:
        return True
    for op, target in comparators:
        if (
            target.prerelease is not None
            and (target.major, target.minor, target.patch) == (v.major, v.minor, v.patch)
        ):
            return True
    return False


def _and_set_satisfied(v, comparators):
    if not _and_set_ok(v, comparators):
        return False
    for op, target in comparators:
        if op == "^":
            lo, hi = _caret_bounds(target)
            if not (v >= lo and v < hi):
                return False
        elif op == "~":
            lo, hi = _tilde_bounds(target)
            if not (v >= lo and v < hi):
                return False
        else:
            if not _cmp_op(op, v, target):
                return False
    return True


def satisfies(version_str, range_str):
    v = parse(version_str)
    for alt in range_str.split("||"):
        comparators = []
        for token in alt.split():
            if not token:
                continue
            if len(token) >= 2 and token[0] in "=<>^~" and token[1] in "=<>":
                op, vs = token[0:2], token[2:]
            elif token[0] in "=<>^~":
                op, vs = token[0], token[1:]
            else:
                op, vs = "=", token
            comparators.append((op, parse(vs)))
        if _and_set_satisfied(v, comparators):
            return True
    return False
```