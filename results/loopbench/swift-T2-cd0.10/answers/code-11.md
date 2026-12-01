

```python
"""Semantic version parsing, comparison, and range matching (SemVer 2.0)."""
import functools
import re

__all__ = ["Version", "parse", "satisfies"]

# Full SemVer 2.0 pattern:
#   major.minor.patch[-prerelease][+build]
# Prerelease: dot-separated identifiers (alphanumeric + hyphen), no empty ids.
# Build: dot-separated identifiers (alphanumeric + hyphen), no empty ids.
# Leading zeros are NOT allowed in numeric identifiers (major, minor, patch,
# and numeric prerelease identifiers). We validate those separately.

_SEMVER_RE = re.compile(
    r"^(?P<major>0|[1-9]\d*)\."
    r"(?P<minor>0|[1-9]\d*)\."
    r"(?P<patch>0|[1-9]\d*)"
    r"(?:-(?P<prerelease>(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?"
    r"(?:\+(?P<build>[0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$"
)


def _parse_prerelease_ids(prerelease_str):
    """Parse prerelease string into list of identifiers.

    Each identifier is either an int (if all digits) or a str.
    Raises ValueError for empty identifiers (shouldn't happen with regex)
    or leading zeros in numeric identifiers.
    """
    if prerelease_str is None:
        return []
    ids = prerelease_str.split(".")
    result = []
    for ident in ids:
        if not ident:
            raise ValueError(f"empty prerelease identifier in {prerelease_str!r}")
        if ident.isdigit():
            # Check for leading zeros
            if len(ident) > 1 and ident[0] == '0':
                raise ValueError(f"leading zero in numeric prerelease identifier {ident!r}")
            result.append(int(ident))
        else:
            result.append(ident)
    return result


def _parse_build_ids(build_str):
    """Parse build metadata string into list of identifiers."""
    if build_str is None:
        return []
    ids = build_str.split(".")
    for ident in ids:
        if not ident:
            raise ValueError(f"empty build identifier in {build_str!r}")
    return ids


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch, prerelease=None, build=None):
        self.major = major
        self.minor = minor
        self.patch = patch
        # prerelease: list of identifiers (int or str), or None/[] for release
        # build: list of identifiers (str), or None/[] for no build
        self.prerelease = list(prerelease) if prerelease else []
        self.build = list(build) if build else []

    def _key(self):
        """Return a sort key implementing SemVer 2.0 precedence.

        Precedence:
        1. major.minor.patch compared numerically.
        2. A version with prerelease has lower precedence than without.
        3. Prerelease identifiers compared left to right:
           - Numeric identifiers compared as integers.
           - Numeric < alphanumeric.
           - Alphanumeric compared by ASCII sort order.
           - Longer set wins if all preceding are equal.
        4. Build metadata is IGNORED for precedence.
        """
        # Part 1: major.minor.patch
        mmp = (self.major, self.minor, self.patch)

        # Part 2: release (no prerelease) > prerelease
        # Use 0 for release, 1 for prerelease (so release sorts after)
        has_pre = 1 if self.prerelease else 0

        # Part 3: prerelease identifiers
        # For sorting: numeric < alphanumeric.
        # We represent each identifier as a tuple:
        #   (0, value) for numeric
        #   (1, value) for alphanumeric
        # This ensures numeric < alphanumeric.
        pre_key = []
        for ident in self.prerelease:
            if isinstance(ident, int):
                pre_key.append((0, ident))
            else:
                pre_key.append((1, ident))

        return (mmp, has_pre, pre_key)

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
            s += "-" + ".".join(str(i) for i in self.prerelease)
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
    """Parse a SemVer 2.0 version string into a Version object.

    Raises ValueError for invalid versions, including:
    - Leading zeros in numeric identifiers (major, minor, patch, numeric prerelease).
    - Empty identifiers.
    """
    if not isinstance(s, str):
        raise ValueError(f"expected string, got {type(s).__name__}")
    s = s.strip()
    m = _SEMVER_RE.match(s)
    if not m:
        raise ValueError(f"invalid version {s!r}")

    major = int(m.group("major"))
    minor = int(m.group("minor"))
    patch = int(m.group("patch"))
    prerelease_str = m.group("prerelease")
    build_str = m.group("build")

    prerelease = _parse_prerelease_ids(prerelease_str)
    build = _parse_build_ids(build_str)

    return Version(major, minor, patch, prerelease, build)


def _parse_comparator(comp):
    """Parse a single comparator string into (op, Version).

    op is one of: '=', '>', '>=', '<', '<=', '^', '~'
    """
    comp = comp.strip()
    if not comp:
        raise ValueError("empty comparator")

    # Check for operator prefix
    for op in ('>=', '<=', '>', '<', '^', '~', '='):
        if comp.startswith(op):
            v_str = comp[len(op):].strip()
            if not v_str:
                raise ValueError(f"missing version after operator {op!r}")
            v = parse(v_str)
            return (op, v)

    # No operator: treat as '='
    v = parse(comp)
    return ('=', v)


def _expand_caret(v):
    """Expand ^V into (lower, upper) bounds.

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
    return (lower, upper)


def _expand_tilde(v):
    """Expand ~V into (lower, upper) bounds.

    ~1.2.3 -> >=1.2.3 <1.3.0
    ~0.2.3 -> >=0.2.3 <0.3.0
    """
    lower = v
    upper = Version(v.major, v.minor + 1, 0)
    return (lower, upper)


def _satisfies_and_set(version, comparators):
    """Check if version satisfies all comparators in an AND set.

    comparators: list of (op, Version) tuples.
    Returns True if version satisfies all.

    Prerelease rule: a prerelease version only satisfies this AND-set
    if some comparator in the set names a version with the same
    major.minor.patch that also has a prerelease.
    """
    # Check prerelease rule
    if version.prerelease:
        # Find if any comparator has same major.minor.patch AND has a prerelease
        has_matching_pre = False
        for op, v in comparators:
            if (v.major == version.major and
                v.minor == version.minor and
                v.patch == version.patch and
                v.prerelease):
                has_matching_pre = True
                break
        if not has_matching_pre:
            return False

    # Check each comparator
    for op, v in comparators:
        if op == '=':
            if not (version == v):
                return False
        elif op == '>':
            if not (version > v):
                return False
        elif op == '>=':
            if not (version >= v):
                return False
        elif op == '<':
            if not (version < v):
                return False
        elif op == '<=':
            if not (version <= v):
                return False
        elif op == '^':
            lower, upper = _expand_caret(v)
            if not (version >= lower and version < upper):
                return False
        elif op == '~':
            lower, upper = _expand_tilde(v)
            if not (version >= lower and version < upper):
                return False
        else:
            raise ValueError(f"unknown operator {op!r}")

    return True


def satisfies(version_str, range_str):
    """Check if a version string satisfies a SemVer range string.

    Range syntax:
    - `||` separates OR alternatives.
    - Space-separated comparators within an alternative form an AND set.
    - Comparators: =V, V (same as =), >V, >=V, <V, <=V, ^V, ~V.

    Prerelease rule: a prerelease version only satisfies an AND-set
    if some comparator in that AND-set names a version with the same
    major.minor.patch that also has a prerelease.
    """
    version = parse(version_str)

    # Split by || for OR alternatives
    alternatives = range_str.split("||")

    for alt in alternatives:
        # Split by whitespace for AND comparators
        comp_strs = alt.split()
        if not comp_strs:
            # Empty alternative: matches nothing (or everything? npm treats empty as *)
            # We'll treat empty as matching everything (like npm's *)
            # Actually, let's be strict: empty alternative matches nothing.
            # But to be safe, if the whole range is empty, it might mean "any".
            # Let's say empty alternative = no constraints = matches all.
            # Prerelease rule: no comparators, so no prerelease comparator.
            # A prerelease version would NOT satisfy (no matching prerelease comparator).
            # A release version WOULD satisfy.
            if not version.prerelease:
                return True
            continue

        comparators = [_parse_comparator(cs) for cs in comp_strs]

        if _satisfies_and_set(version, comparators):
            return True

    return False
```