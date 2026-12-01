

```python
"""Semantic version parsing, comparison, and range matching."""
import functools
import re

__all__ = ["Version", "parse", "satisfies"]

_VERSION_RE = re.compile(
    r"^(\d+)\.(\d+)\.(\d+)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)
_IDENTIFIER_RE = re.compile(r"^[0-9A-Za-z-]+$")


def _normalize_identifiers(value, *, prerelease=False):
    if value is None:
        return None

    if isinstance(value, str):
        if value == "":
            return None
        parts = value.split(".")
    else:
        try:
            parts = list(value)
        except TypeError:
            raise ValueError(f"invalid identifiers {value!r}")

    normalized = []
    for part in parts:
        if not isinstance(part, str):
            part = str(part)

        if not part:
            raise ValueError("empty version identifier")

        if not _IDENTIFIER_RE.match(part):
            raise ValueError(f"invalid version identifier {part!r}")

        if prerelease and part.isdigit() and len(part) > 1 and part[0] == "0":
            raise ValueError(f"numeric identifier {part!r} must not have leading zeros")

        normalized.append(part)

    if not normalized:
        return None

    return ".".join(normalized)


def _identifier_key(identifier):
    if identifier.isdigit():
        return (0, int(identifier), "")
    return (1, 0, identifier)


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch, prerelease=None, build=None):
        try:
            major = int(major)
            minor = int(minor)
            patch = int(patch)
        except (TypeError, ValueError, OverflowError):
            raise ValueError(f"invalid version numbers {major!r}, {minor!r}, {patch!r}")

        if major < 0 or minor < 0 or patch < 0:
            raise ValueError("version numbers must be non-negative")

        self.major = major
        self.minor = minor
        self.patch = patch
        self.prerelease = _normalize_identifiers(prerelease, prerelease=True)
        self.build = _normalize_identifiers(build, prerelease=False)

    def _precedence_key(self):
        if self.prerelease is not None:
            identifiers = tuple(
                _identifier_key(identifier)
                for identifier in self.prerelease.split(".")
            )
            return (self.major, self.minor, self.patch, 0, identifiers)

        return (self.major, self.minor, self.patch, 1, ())

    def _eq_key(self):
        return (self.major, self.minor, self.patch, self.prerelease)

    def __eq__(self, other):
        if not isinstance(other, Version):
            return NotImplemented
        return self._eq_key() == other._eq_key()

    def __lt__(self, other):
        if not isinstance(other, Version):
            return NotImplemented
        return self._precedence_key() < other._precedence_key()

    def __hash__(self):
        return hash(self._eq_key())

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
    if not isinstance(s, str):
        raise ValueError(f"invalid version {s!r}")

    s = s.strip()
    m = _VERSION_RE.match(s)
    if not m:
        raise ValueError(f"invalid version {s!r}")

    major_s, minor_s, patch_s, pre_s, build_s = m.groups()

    for part in (major_s, minor_s, patch_s):
        if len(part) > 1 and part[0] == "0":
            raise ValueError(f"numeric identifier {part!r} must not have leading zeros")

    prerelease = _normalize_identifiers(pre_s, prerelease=True) if pre_s is not None else None
    build = _normalize_identifiers(build_s, prerelease=False) if build_s is not None else None

    return Version(int(major_s), int(minor_s), int(patch_s), prerelease, build)


def _parse_comparator(token):
    token = token.strip()
    if not token:
        raise ValueError("empty comparator")

    if token[0] in ">=<!^~":
        if token.startswith(">="):
            op, version_str = ">=", token[2:]
        elif token.startswith("<="):
            op, version_str = "<=", token[2:]
        elif token[0] == ">":
            op, version_str = ">", token[1:]
        elif token[0] == "<":
            op, version_str = "<", token[1:]
        elif token[0] == "=":
            op, version_str = "=", token[1:]
        elif token[0] == "^":
            op, version_str = "^", token[1:]
        elif token[0] == "~":
            op, version_str = "~", token[1:]
        else:
            raise ValueError(f"invalid comparator {token!r}")

        base = parse(version_str)

        if op == "^":
            return _caret_comparators(base)
        if op == "~":
            return _tilde_comparators(base)

        return [(op, base)]

    return [("=" , parse(token))]


def _caret_comparators(base):
    lower = (">=", base)

    if base.major > 0:
        upper = ("<", Version(base.major + 1, 0, 0))
    elif base.minor > 0:
        upper = ("<", Version(base.major, base.minor + 1, 0))
    else:
        upper = ("<", Version(base.major, base.minor, base.patch + 1))

    return [lower, upper]


def _tilde_comparators(base):
    lower = (">=", base)

    if base.minor > 0:
        upper = ("<", Version(base.major, base.minor + 1, 0))
    else:
        upper = ("<", Version(base.major, base.minor, base.patch + 1))

    return [lower, upper]


def _satisfies_and(version, comparators):
    if not comparators:
        return True

    if version.prerelease is not None:
        names_prerelease = any(
            base.prerelease is not None
            and base.major == version.major
            and base.minor == version.minor
            and base.patch == version.patch
            for _, base in comparators
        )
        if not names_prerelease:
            return False

    for op, base in comparators:
        if op == "=":
            if version != base:
                return False
        elif op == ">":
            if not version > base:
                return False
        elif op == ">=":
            if not version >= base:
                return False
        elif op == "<":
            if not version < base:
                return False
        elif op == "<=":
            if not version <= base:
                return False
        else:
            raise ValueError(f"unknown comparator operator {op!r}")

    return True


def satisfies(version_str, range_str):
    if isinstance(version_str, Version):
        version = version_str
    else:
        version = parse(version_str)

    if not isinstance(range_str, str):
        raise ValueError(f"invalid range {range_str!r}")

    if not range_str.strip():
        return True

    for alternative in re.split(r"\s*\|\|\s*", range_str):
        tokens = alternative.split()
        if not tokens:
            continue

        comparators = []
        for token in tokens:
            comparators.extend(_parse_comparator(token))

        if _satisfies_and(version, comparators):
            return True

    return False
```