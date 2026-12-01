

```python
"""Semantic version parsing and comparison."""
import functools
import re

__all__ = ["Version", "parse", "satisfies"]

_RE = re.compile(
    r"^(\d+)\.(\d+)\.(\d+)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)


def _validate_numeric(s):
    if s != str(int(s)):
        raise ValueError(f"leading zeros not allowed in {s!r}")


def _prerelease_key(prerelease):
    if prerelease is None:
        return (1,)
    parts = []
    for ident in prerelease.split("."):
        if ident.isdigit():
            parts.append((0, int(ident), ""))
        else:
            parts.append((1, 0, ident))
    return (0, tuple(parts))


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch, prerelease=None, build=None):
        self.major, self.minor, self.patch = major, minor, patch
        self.prerelease = prerelease
        self.build = build

    def _key(self):
        return (self.major, self.minor, self.patch, _prerelease_key(self.prerelease))

    def __eq__(self, other):
        return self._key() == other._key()

    def __lt__(self, other):
        return self._key() < other._key()

    def __hash__(self):
        return hash(self._key())

    def __str__(self):
        s = f"{self.major}.{self.minor}.{self.patch}"
        if self.prerelease:
            s += f"-{self.prerelease}"
        if self.build:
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
    major_s, minor_s, patch_s, prerelease, build = m.groups()
    _validate_numeric(major_s)
    _validate_numeric(minor_s)
    _validate_numeric(patch_s)
    if prerelease:
        for ident in prerelease.split("."):
            if ident.isdigit():
                _validate_numeric(ident)
    return Version(int(major_s), int(minor_s), int(patch_s), prerelease, build)


def _caret_range(v):
    lower = v
    if v.major > 0:
        upper = Version(v.major + 1, 0, 0)
    elif v.minor > 0:
        upper = Version(0, v.minor + 1, 0)
    else:
        upper = Version(0, 0, v.patch + 1)
    return (lower, upper)


def _tilde_range(v):
    lower = v
    upper = Version(v.major, v.minor + 1, 0)
    return (lower, upper)


def _satisfies_and(version, comparators):
    # npm prerelease rule: a prerelease version only satisfies an AND-set
    # if some comparator in that set names a version with the same
    # major.minor.patch that also has a prerelease.
    if version.prerelease is not None:
        has_matching_prerelease = any(
            c.prerelease is not None
            and c.major == version.major
            and c.minor == version.minor
            and c.patch == version.patch
            for c in comparators
        )
        if not has_matching_prerelease:
            return False

    for op, target in comparators:
        if op == "=":
            if not (version == target):
                return False
        elif op == ">":
            if not (version > target):
                return False
        elif op == ">=":
            if not (version >= target):
                return False
        elif op == "<":
            if not (version < target):
                return False
        elif op == "<=":
            if not (version <= target):
                return False
        elif op == "^":
            lower, upper = _caret_range(target)
            if not (version >= lower and version < upper):
                return False
        elif op == "~":
            lower, upper = _tilde_range(target)
            if not (version >= lower and version < upper):
                return False
        else:
            raise ValueError(f"unknown comparator {op!r}")
    return True


def satisfies(version_str, range_str):
    version = parse(version_str)
    for alternative in range_str.split("||"):
        comparators = []
        for token in alternative.split():
            if token.startswith(">="):
                comparators.append((">=", parse(token[2:])))
            elif token.startswith("<="):
                comparators.append(("<=", parse(token[2:])))
            elif token.startswith(">"):
                comparators.append((">", parse(token[1:])))
            elif token.startswith("<"):
                comparators.append(("<", parse(token[1:])))
            elif token.startswith("^"):
                comparators.append(("^", parse(token[1:])))
            elif token.startswith("~"):
                comparators.append(("~", parse(token[1:])))
            elif token.startswith("="):
                comparators.append(("=", parse(token[1:])))
            else:
                comparators.append(("=", parse(token)))
        if _satisfies_and(version, comparators):
            return True
    return False
```