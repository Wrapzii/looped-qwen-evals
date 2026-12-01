

```python
"""Semantic version parsing, comparison, and range matching."""
import functools
import re

__all__ = ["Version", "parse", "satisfies"]

# SemVer 2.0: major.minor.patch[-prerelease][+build]
# - major, minor, patch: non-negative integers, no leading zeros
# - prerelease: dot-separated identifiers, alphanumeric + hyphen, no empty ids
# - build: dot-separated identifiers, alphanumeric + hyphen, no empty ids
_RE = re.compile(
    r"^(?P<major>0|[1-9]\d*)\."
    r"(?P<minor>0|[1-9]\d*)\."
    r"(?P<patch>0|[1-9]\d*)"
    r"(?:-(?P<prerelease>[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+(?P<build>[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)


def _parse_prerelease_ids(s):
    """Parse prerelease string into list of identifiers.

    Each identifier is either an int (if all digits) or a str.
    Raises ValueError for empty identifiers (shouldn't happen with regex)
    or leading zeros in numeric identifiers.
    """
    if s is None:
        return []
    ids = s.split(".")
    result = []
    for ident in ids:
        if not ident:
            raise ValueError(f"empty prerelease identifier in {s!r}")
        if ident.isdigit():
            # Reject leading zeros in numeric identifiers
            if len(ident) > 1 and ident[0] == '0':
                raise ValueError(f"leading zero in numeric prerelease identifier {ident!r}")
            result.append(int(ident))
        else:
            result.append(ident)
    return result


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch, prerelease=None, build=None):
        self.major = major
        self.minor = minor
        self.patch = patch
        # prerelease: list of identifiers (int or str), or None/[] for release
        # build: string or None
        self.prerelease = prerelease if prerelease is not None else []
        self.build = build

    def _prerelease_key(self):
        """Return a sortable key for prerelease identifiers.

        SemVer 2.0 precedence rules:
        - A version WITHOUT a prerelease has higher precedence than one WITH.
        - Prerelease identifiers are compared left to right.
        - Numeric identifiers have lower precedence than alphanumeric.
        - Numeric identifiers are compared numerically.
        - Alphanumeric identifiers are compared lexically (ASCII sort).
        - A longer set of prerelease fields has higher precedence if all
          preceding identifiers are equal.
        """
        if not self.prerelease:
            # No prerelease: highest precedence in this tier
            # Use a key that sorts AFTER any prerelease key
            return (1,)
        # Has prerelease: lower precedence than release
        # Build a tuple where each element is sortable:
        #   numeric -> (0, value, '')  [lower than alphanumeric]
        #   alpha   -> (1, 0, value)   [higher than numeric]
        parts = []
        for ident in self.prerelease:
            if isinstance(ident, int):
                parts.append((0, ident, ''))
            else:
                parts.append((1, 0, ident))
        return (0, tuple(parts))

    def _key(self):
        return (self.major, self.minor, self.patch, self._prerelease_key())

    def __eq__(self, other):
        if not isinstance(other, Version):
            return NotImplemented
        # Build metadata is ignored for equality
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
            s += "-" + ".".join(str(p) for p in self.prerelease)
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
    if not isinstance(s, str):
        raise ValueError(f"invalid version {s!r}")
    m = _RE.match(s.strip())
    if not m:
        raise ValueError(f"invalid version {s!r}")
    major = int(m.group("major"))
    minor = int(m.group("minor"))
    patch = int(m.group("patch"))
    prerelease_str = m.group("prerelease")
    build_str = m.group("build")
    prerelease = _parse_prerelease_ids(prerelease_str)
    return Version(major, minor, patch, prerelease, build_str)


def _parse_comparator(comp):
    """Parse a single comparator string into (op, Version).

    Returns (op, version) where op is one of:
      '=', '>', '>=', '<', '<=', '^', '~'
    """
    comp = comp.strip()
    if not comp:
        raise ValueError("empty comparator")

    # Check for operator prefix
    if comp.startswith(">="):
        op = ">="
        vstr = comp[2:].strip()
    elif comp.startswith("<="):
        op = "<="
        vstr = comp[2:].strip()
    elif comp.startswith(">"):
        op = ">"
        vstr = comp[1:].strip()
    elif comp.startswith("<"):
        op = "<"
        vstr = comp[1:].strip()
    elif comp.startswith("^"):
        op = "^"
        vstr = comp[1:].strip()
    elif comp.startswith("~"):
        op = "~"
        vstr = comp[1:].strip()
    elif comp.startswith("="):
        op = "="
        vstr = comp[1:].strip()
    else:
        op = "="
        vstr = comp

    if not vstr:
        raise ValueError(f"missing version in comparator {comp!r}")
    return op, parse(vstr)


def _caret_range(v):
    """Return (lower, upper) Version bounds for ^V.

    ^1.2.3 -> >=1.2.3 <2.0.0
    ^0.2.3 -> >=0.2.3 <0.3.0
    ^0.0.3 -> >=0.0.3 <0.0.4
    """
    lower = v
    if v.major > 0:
        upper = Version(v.major + 1, 0, 0)
    elif v.minor > 0:
        upper = Version(0, v.minor + 1, 0)
    else:
        upper = Version(0, 0, v.patch + 1)
    return lower, upper


def _tilde_range(v):
    """Return (lower, upper) Version bounds for ~V.

    ~1.2.3 -> >=1.2.3 <1.3.0
    """
    lower = v
    upper = Version(v.major, v.minor + 1, 0)
    return lower, upper


def _satisfies_and_set(version, comparators):
    """Check if version satisfies all comparators in an AND-set.

    comparators: list of (op, Version) tuples.
    Returns True if version satisfies all.
    """
    # npm prerelease rule: a prerelease version only satisfies a range if
    # some comparator in the same AND-set names a version with the same
    # major.minor.patch that also has a prerelease.
    if version.prerelease:
        has_prerelease_comparator = False
        for op, cv in comparators:
            if cv.prerelease and (
                cv.major == version.major
                and cv.minor == version.minor
                and cv.patch == version.patch
            ):
                has_prerelease_comparator = True
                break
        if not has_prerelease_comparator:
            return False

    for op, cv in comparators:
        if op == "=":
            if not (version == cv):
                return False
        elif op == ">":
            if not (version > cv):
                return False
        elif op == ">=":
            if not (version >= cv):
                return False
        elif op == "<":
            if not (version < cv):
                return False
        elif op == "<=":
            if not (version <= cv):
                return False
        elif op == "^":
            lower, upper = _caret_range(cv)
            if not (version >= lower and version < upper):
                return False
        elif op == "~":
            lower, upper = _tilde_range(cv)
            if not (version >= lower and version < upper):
                return False
        else:
            raise ValueError(f"unknown operator {op!r}")
    return True


def satisfies(version_str, range_str):
    """Check if a version string satisfies a SemVer range string.

    A range is a space-separated AND of comparators, and `||` separates
    OR alternatives.

    Comparators: =V, V (same as =), >V, >=V, <V, <=V, ^V, ~V
    """
    version = parse(version_str)
    # Split on || for OR alternatives
    alternatives = range_str.split("||")
    for alt in alternatives:
        # Split on whitespace for AND comparators
        comp_strs = alt.split()
        if not comp_strs:
            continue
        comparators = [_parse_comparator(cs) for cs in comp_strs]
        if _satisfies_and_set(version, comparators):
            return True
    return False
```