

```python
"""Semantic version parsing and comparison."""
import functools
import re

__all__ = ["Version", "parse", "satisfies"]

_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+([0-9A-Za-z.-]+))?$")


def _validate_identifier(s):
    if not s:
        raise ValueError("empty identifier")
    if s.isdigit() and len(s) > 1 and s[0] == '0':
        raise ValueError(f"leading zeros in numeric identifier {s!r}")


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch, prerelease=None, build=None):
        self.major, self.minor, self.patch = major, minor, patch
        self.prerelease = tuple(prerelease) if prerelease else ()
        self.build = build

    def _key(self):
        if self.prerelease:
            norm = tuple((0, int(p)) if p.isdigit() else (1, p) for p in self.prerelease)
            return (self.major, self.minor, self.patch, 0, norm)
        return (self.major, self.minor, self.patch, 1)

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
    major, minor, patch, prerelease, build = m.groups()
    for x in (major, minor, patch):
        if x != str(int(x)):
            raise ValueError(f"leading zeros in {x!r}")
    if prerelease:
        for p in prerelease.split('.'):
            _validate_identifier(p)
    if build:
        for p in build.split('.'):
            _validate_identifier(p)
    return Version(int(major), int(minor), int(patch),
                   prerelease.split('.') if prerelease else None,
                   build)


def _parse_comparator(comp):
    if comp.startswith('>='):
        return '>=', comp[2:]
    if comp.startswith('<='):
        return '<=', comp[2:]
    if comp.startswith('>'):
        return '>', comp[1:]
    if comp.startswith('<'):
        return '<', comp[1:]
    if comp.startswith('='):
        return '=', comp[1:]
    if comp.startswith('^'):
        return '^', comp[1:]
    if comp.startswith('~'):
        return '~', comp[1:]
    return '=', comp


def satisfies(version_str, range_str):
    v = parse(version_str)
    for or_part in range_str.split('||'):
        comps = or_part.split()
        if not comps:
            continue

        # Prerelease rule: a prerelease version only satisfies this AND-set
        # if some comparator names a version with the same major.minor.patch
        # that also has a prerelease.
        if v.prerelease:
            found = False
            for c in comps:
                _, ver_str = _parse_comparator(c)
                try:
                    target = parse(ver_str)
                    if (target.major == v.major and target.minor == v.minor and
                        target.patch == v.patch and target.prerelease):
                        found = True
                        break
                except ValueError:
                    pass
            if not found:
                continue

        and_valid = True
        for c in comps:
            op, ver_str = _parse_comparator(c)
            target = parse(ver_str)
            if op == '=':
                if not (v == target):
                    and_valid = False
                    break
            elif op == '>':
                if not (v > target):
                    and_valid = False
                    break
            elif op == '>=':
                if not (v >= target):
                    and_valid = False
                    break
            elif op == '<':
                if not (v < target):
                    and_valid = False
                    break
            elif op == '<=':
                if not (v <= target):
                    and_valid = False
                    break
            elif op == '^':
                if target.major > 0:
                    upper = Version(target.major + 1, 0, 0)
                elif target.minor > 0:
                    upper = Version(0, target.minor + 1, 0)
                else:
                    upper = Version(0, 0, target.patch + 1)
                if not (v >= target and v < upper):
                    and_valid = False
                    break
            elif op == '~':
                upper = Version(target.major, target.minor + 1, 0)
                if not (v >= target and v < upper):
                    and_valid = False
                    break
            else:
                raise ValueError(f"unknown operator {op!r}")

        if and_valid:
            return True
    return False
```