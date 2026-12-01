

```python
"""Semantic version parsing, comparison, and range matching."""
import functools
import re

__all__ = ["Version", "parse", "satisfies"]

_VERSION_RE = re.compile(
    r"^(?P<major>\d+)\.(?P<minor>\d+)\.(?P<patch>\d+)"
    r"(?:-(?P<prerelease>[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+(?P<build>[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)


def _validate_identifier(ident):
    if not ident:
        raise ValueError("empty identifier")
    if re.fullmatch(r"\d+", ident) and len(ident) > 1 and ident[0] == "0":
        raise ValueError(f"leading zeros in numeric identifier {ident!r}")


def _parse_version(s):
    m = _VERSION_RE.match(s.strip())
    if not m:
        raise ValueError(f"invalid version {s!r}")

    major = int(m.group("major"))
    minor = int(m.group("minor"))
    patch = int(m.group("patch"))

    prerelease = m.group("prerelease")
    prerelease_ids = []
    if prerelease is not None:
        for ident in prerelease.split("."):
            _validate_identifier(ident)
            prerelease_ids.append(ident)

    build = m.group("build")
    build_ids = []
    if build is not None:
        for ident in build.split("."):
            _validate_identifier(ident)
            build_ids.append(ident)

    return Version(major, minor, patch, prerelease_ids, build_ids)


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch, prerelease=None, build=None):
        self.major = major
        self.minor = minor
        self.patch = patch
        self.prerelease = list(prerelease) if prerelease is not None else []
        self.build = list(build) if build is not None else []

    def _key(self):
        # SemVer 2.0 precedence:
        # 1. major.minor.patch
        # 2. prerelease < release
        # 3. prerelease identifiers compared left to right:
        #    - numeric identifiers compared numerically
        #    - numeric < alphanumeric (ASCII order)
        #    - longer list wins if all preceding are equal
        # Build metadata is ignored for precedence and equality.
        core = (self.major, self.minor, self.patch)
        if self.prerelease:
            # 0 = has prerelease (lower precedence than release)
            pre_key = (0, tuple(
                (0, int(ident)) if ident.isdigit() else (1, ident)
                for ident in self.prerelease
            ))
        else:
            # 1 = release (higher precedence than prerelease)
            pre_key = (1,)
        return (core, pre_key)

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
    return _parse_version(s)


def _parse_comparator(comp):
    """Parse a single comparator string into (op, Version)."""
    comp = comp.strip()
    if not comp:
        raise ValueError("empty comparator")

    if comp.startswith("^"):
        return ("^", _parse_version(comp[1:]))
    if comp.startswith("~"):
        return ("~", _parse_version(comp[1:]))
    if comp.startswith(">="):
        return (">=", _parse_version(comp[2:]))
    if comp.startswith("<="):
        return ("<=", _parse_version(comp[2:]))
    if comp.startswith(">"):
        return (">", _parse_version(comp[1:]))
    if comp.startswith("<"):
        return ("<", _parse_version(comp[1:]))
    if comp.startswith("="):
        return ("=", _parse_version(comp[1:]))
    return ("=", _parse_version(comp))


def _expand_caret(v):
    """Expand ^V into (lower, upper) bounds."""
    lower = v
    if v.major > 0:
        upper = Version(v.major + 1, 0, 0)
    elif v.minor > 0:
        upper = Version(0, v.minor + 1, 0)
    else:
        upper = Version(0, 0, v.patch + 1)
    return (">=", lower), ("<", upper)


def _expand_tilde(v):
    """Expand ~V into (lower, upper) bounds."""
    lower = v
    upper = Version(v.major, v.minor + 1, 0)
    return (">=", lower), ("<", upper)


def _comparator_satisfies(op, target, version):
    """Check if version satisfies a single (op, target) comparator."""
    if op == "=":
        return version == target
    if op == ">":
        return version > target
    if op == ">=":
        return version >= target
    if op == "<":
        return version < target
    if op == "<=":
        return version <= target
    raise ValueError(f"unknown operator {op!r}")


def _and_set_satisfies(comparators, version):
    """Check if version satisfies all comparators in an AND set."""
    # npm prerelease rule: a prerelease version only satisfies a range
    # if some comparator in the same AND-set names a version with the
    # same major.minor.patch that also has a prerelease.
    if version.prerelease:
        has_matching_prerelease = any(
            c.major == version.major
            and c.minor == version.minor
            and c.patch == version.patch
            and c.prerelease
            for _, c in comparators
        )
        if not has_matching_prerelease:
            return False

    for op, target in comparators:
        if not _comparator_satisfies(op, target, version):
            return False
    return True


def satisfies(version_str, range_str):
    """Check if a version string satisfies a SemVer range string.

    A range is a space-separated AND of comparators, and `||` separates
    OR alternatives. Comparators: =V, V (same as =), >V, >=V, <V, <=V,
    ^V, ~V.
    """
    version = _parse_version(version_str)

    for alternative in range_str.split("||"):
        parts = alternative.strip().split()
        if not parts:
            continue

        comparators = []
        for part in parts:
            op, target = _parse_comparator(part)
            if op == "^":
                comparators.extend(_expand_caret(target))
            elif op == "~":
                comparators.extend(_expand_tilde(target))
            else:
                comparators.append((op, target))

        if _and_set_satisfies(comparators, version):
            return True

    return False
```