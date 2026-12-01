

```python
"""Semantic version parsing and comparison."""
import functools
import re

__all__ = ["Version", "parse", "satisfies"]

_RE = re.compile(
    r"^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)


def _validate_identifiers(ids):
    for ident in ids:
        if not ident:
            raise ValueError(f"empty identifier in {ids!r}")
        if ident.isdigit() and len(ident) > 1 and ident[0] == '0':
            raise ValueError(f"leading zeros in numeric identifier {ident!r}")


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch, prerelease=None, build=None):
        self.major, self.minor, self.patch = major, minor, patch
        self.prerelease = tuple(prerelease) if prerelease else ()
        self.build = build

    def _key(self):
        if self.prerelease:
            pre = (0, tuple(
                (0, int(i)) if i.isdigit() else (1, i)
                for i in self.prerelease
            ))
        else:
            pre = (1,)
        return (self.major, self.minor, self.patch, pre)

    def __eq__(self, other):
        return self._key() == other._key()

    def __lt__(self, other):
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
    major, minor, patch, pre, build = m.groups()
    pre_ids = pre.split('.') if pre else None
    if pre_ids:
        _validate_identifiers(pre_ids)
    if build:
        _validate_identifiers(build.split('.'))
    return Version(int(major), int(minor), int(patch), pre_ids, build)


def satisfies(version_str, range_str):
    v = parse(version_str)
    or_parts = range_str.split('||')
    for or_part in or_parts:
        and_comparators = [c.strip() for c in or_part.split() if c.strip()]
        if not and_comparators:
            continue
        lower = None
        upper = None
        has_pre_same_triplet = False
        for comp in and_comparators:
            if comp.startswith('>='):
                cv = parse(comp[2:])
                if lower is None or cv > lower:
                    lower = cv
                if v.prerelease and cv.prerelease and (cv.major, cv.minor, cv.patch) == (v.major, v.minor, v.patch):
                    has_pre_same_triplet = True
            elif comp.startswith('>'):
                cv = parse(comp[1:])
                if lower is None or cv >= lower:
                    lower = cv
                if v.prerelease and cv.prerelease and (cv.major, cv.minor, cv.patch) == (v.major, v.minor, v.patch):
                    has_pre_same_triplet = True
            elif comp.startswith('<='):
                cv = parse(comp[2:])
                if upper is None or cv < upper:
                    upper = cv
                if v.prerelease and cv.prerelease and (cv.major, cv.minor, cv.patch) == (v.major, v.minor, v.patch):
                    has_pre_same_triplet = True
            elif comp.startswith('<'):
                cv = parse(comp[1:])
                if upper is None or cv <= upper:
                    upper = cv
                if v.prerelease and cv.prerelease and (cv.major, cv.minor, cv.patch) == (v.major, v.minor, v.patch):
                    has_pre_same_triplet = True
            elif comp.startswith('^'):
                cv = parse(comp[1:])
                if lower is None or cv > lower:
                    lower = cv
                if cv.major > 0:
                    up = Version(cv.major + 1, 0, 0)
                elif cv.minor > 0:
                    up = Version(0, cv.minor + 1, 0)
                else:
                    up = Version(0, 0, cv.patch + 1)
                if upper is None or up < upper:
                    upper = up
                if v.prerelease and cv.prerelease and (cv.major, cv.minor, cv.patch) == (v.major, v.minor, v.patch):
                    has_pre_same_triplet = True
            elif comp.startswith('~'):
                cv = parse(comp[1:])
                if lower is None or cv > lower:
                    lower = cv
                up = Version(cv.major, cv.minor + 1, 0)
                if upper is None or up < upper:
                    upper = up
                if v.prerelease and cv.prerelease and (cv.major, cv.minor, cv.patch) == (v.major, v.minor, v.patch):
                    has_pre_same_triplet = True
            else:
                cv = parse(comp)
                if lower is None or cv > lower:
                    lower = cv
                if upper is None or cv < upper:
                    upper = cv
                if v.prerelease and cv.prerelease and (cv.major, cv.minor, cv.patch) == (v.major, v.minor, v.patch):
                    has_pre_same_triplet = True
        if v.prerelease and not has_pre_same_triplet:
            continue
        if lower is not None and v < lower:
            continue
        if upper is not None and v >= upper:
            continue
        return True
    return False
```