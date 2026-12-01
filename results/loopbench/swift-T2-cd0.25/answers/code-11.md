

```python
"""Semantic version parsing, comparison, and range matching."""
import functools
import re

__all__ = ["Version", "parse", "satisfies"]

# SemVer 2.0: X.Y.Z[-prerelease][+build]
_RE = re.compile(
    r"^(\d+)\.(\d+)\.(\d+)"
    r"(?:-([0-9A-Za-z\-]+(?:\.[0-9A-Za-z\-]+)*))?"
    r"(?:\+([0-9A-Za-z\-]+(?:\.[0-9A-Za-z\-]+)*))?$"
)


def _validate_identifiers(prerelease, build):
    for name, value in (("prerelease", prerelease), ("build", build)):
        if value is None:
            continue
        for ident in value.split("."):
            if ident == "":
                raise ValueError(f"empty {name} identifier")
            if ident.isdigit() and ident != "0" and ident.startswith("0"):
                raise ValueError(f"leading zeros in {name} identifier {ident!r}")


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch, prerelease=None, build=None):
        self.major, self.minor, self.patch = major, minor, patch
        self.prerelease = prerelease
        self.build = build

    def _key(self):
        # Prerelease sorts before release: use 0 for prerelease, 1 for release.
        # Then compare prerelease identifiers per SemVer 2.0 precedence.
        if self.prerelease is None:
            return (self.major, self.minor, self.patch, 1, ())
        ids = []
        for ident in self.prerelease.split("."):
            if ident.isdigit():
                ids.append((0, int(ident), ""))
            else:
                ids.append((1, 0, ident))
        return (self.major, self.minor, self.patch, 0, tuple(ids))

    def __eq__(self, other):
        return self._key() == other._key()

    def __lt__(self, other):
        return self._key() < other._key()

    def __hash__(self):
        return hash(self._key())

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
    m = _RE.match(s.strip())
    if not m:
        raise ValueError(f"invalid version {s!r}")
    major, minor, patch, prerelease, build = m.groups()
    _validate_identifiers(prerelease, build)
    return Version(int(major), int(minor), int(patch), prerelease, build)


def _parse_comparator(comp):
    """Parse a single comparator string into (op, Version)."""
    comp = comp.strip()
    if not comp:
        raise ValueError("empty comparator")
    if comp[0] in (">", "<", "=", "^", "~"):
        op = comp[0]
        v = parse(comp[1:])
    else:
        op = "="
        v = parse(comp)
    return op, v


def _range_bounds(op, v):
    """Return (lower, upper) Version bounds for a comparator, or None if always true."""
    if op == "=":
        return (v, v)
    if op == ">":
        return (v, None)
    if op == ">=":
        return (v, None)
    if op == "<":
        return (None, v)
    if op == "<=":
        return (None, v)
    if op == "^":
        lower = v
        if v.major > 0:
            upper = Version(v.major + 1, 0, 0)
        elif v.minor > 0:
            upper = Version(0, v.minor + 1, 0)
        else:
            upper = Version(0, 0, v.patch + 1)
        return (lower, upper)
    if op == "~":
        lower = v
        upper = Version(v.major, v.minor + 1, 0)
        return (lower, upper)
    raise ValueError(f"unknown operator {op!r}")


def satisfies(version_str, range_str):
    """Check if a version string satisfies a SemVer range string.

    Ranges are space-separated AND comparators, with `||` separating OR alternatives.
    Comparators: =V, V, >V, >=V, <V, <=V, ^V, ~V.
    Prerelease versions only satisfy a range if some comparator in the same AND-set
    names a version with the same major.minor.patch that also has a prerelease.
    """
    v = parse(version_str)
    for alt in range_str.split("||"):
        comparators = [c.strip() for c in alt.split() if c.strip()]
        if not comparators:
            continue
        # Check npm prerelease rule
        if v.prerelease is not None:
            has_same_triple_with_prerelease = False
            for comp in comparators:
                op, cv = _parse_comparator(comp)
                if (cv.major, cv.minor, cv.patch) == (v.major, v.minor, v.patch) \
                        and cv.prerelease is not None:
                    has_same_triple_with_prerelease = True
                    break
            if not has_same_triple_with_prerelease:
                continue

        # Check all comparators in this AND-set
        and_ok = True
        for comp in comparators:
            op, cv = _parse_comparator(comp)
            if op == "=":
                if v != cv:
                    and_ok = False
                    break
            elif op == ">":
                if not (v > cv):
                    and_ok = False
                    break
            elif op == ">=":
                if not (v >= cv):
                    and_ok = False
                    break
            elif op == "<":
                if not (v < cv):
                    and_ok = False
                    break
            elif op == "<=":
                if not (v <= cv):
                    and_ok = False
                    break
            elif op == "^":
                if v.major > 0:
                    upper = Version(v.major + 1, 0, 0)
                elif v.minor > 0:
                    upper = Version(0, v.minor + 1, 0)
                else:
                    upper = Version(0, 0, v.patch + 1)
                if not (v >= cv and v < upper):
                    and_ok = False
                    break
            elif op == "~":
                upper = Version(cv.major, cv.minor + 1, 0)
                if not (v >= cv and v < upper):
                    and_ok = False
                    break
        if and_ok:
            return True
    return False
```