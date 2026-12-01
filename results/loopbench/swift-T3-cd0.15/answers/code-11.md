

```python
"""Semantic version parsing, comparison, and range matching (SemVer 2.0)."""
import functools
import re

__all__ = ["Version", "parse", "satisfies"]

# Full SemVer 2.0 pattern:
#   major.minor.patch[-prerelease][+build]
# Prerelease and build are dot-separated identifiers of [0-9A-Za-z-].
# Leading zeros are allowed in the regex but rejected in parse().
_RE = re.compile(
    r"^(\d+)\.(\d+)\.(\d+)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$"
)


def _validate_identifier(ident):
    """Reject empty identifiers and leading zeros in numeric identifiers."""
    if not ident:
        raise ValueError("empty identifier")
    if re.fullmatch(r"\d+", ident) and len(ident) > 1 and ident[0] == "0":
        raise ValueError(f"leading zeros in numeric identifier {ident!r}")


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch, prerelease=None, build=None):
        self.major = major
        self.minor = minor
        self.patch = patch
        # Store prerelease as a tuple of identifiers for easy comparison
        self.prerelease = tuple(prerelease) if prerelease else None
        self.build = build

    # ------------------------------------------------------------------
    # Precedence key (build metadata is ignored)
    # ------------------------------------------------------------------
    def _key(self):
        # Prerelease sorts *before* release: use (0, prerelease_tuple) vs (1, ())
        if self.prerelease is None:
            pre = (1, ())
        else:
            # Compare identifiers left to right:
            #   - numeric < alphanumeric
            #   - numeric compared numerically
            #   - alphanumeric compared by ASCII
            #   - longer list wins if all preceding are equal
            pre = (0, self.prerelease)
        return (self.major, self.minor, self.patch, pre)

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
        if self.prerelease is not None:
            s += "-" + ".".join(self.prerelease)
        if self.build is not None:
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
    """Parse a SemVer 2.0 version string into a Version object.

    Raises ValueError for invalid versions, leading zeros in numeric
    identifiers, or empty identifiers.
    """
    m = _RE.match(s.strip())
    if not m:
        raise ValueError(f"invalid version {s!r}")

    major, minor, patch, prerelease_str, build_str = m.groups()

    # Validate leading zeros in major/minor/patch
    for name, val in [("major", major), ("minor", minor), ("patch", patch)]:
        if len(val) > 1 and val[0] == "0":
            raise ValueError(f"leading zeros in {name} identifier {val!r}")

    # Validate prerelease identifiers
    prerelease = None
    if prerelease_str is not None:
        prerelease = prerelease_str.split(".")
        for ident in prerelease:
            _validate_identifier(ident)

    # Validate build identifiers
    build = None
    if build_str is not None:
        build = build_str
        for ident in build.split("."):
            _validate_identifier(ident)

    return Version(int(major), int(minor), int(patch), prerelease, build)


# ----------------------------------------------------------------------
# Range matching
# ----------------------------------------------------------------------

def _prerelease_key(ident):
    """Return a sort key for a single prerelease identifier.

    Numeric identifiers sort before alphanumeric ones.
    """
    if re.fullmatch(r"\d+", ident):
        return (0, int(ident), "")
    return (1, 0, ident)


def _compare_prerelease(a, b):
    """Compare two prerelease tuples per SemVer 2.0 precedence.

    Returns -1, 0, or 1.
    """
    for ia, ib in zip(a, b):
        ka, kb = _prerelease_key(ia), _prerelease_key(ib)
        if ka < kb:
            return -1
        if ka > kb:
            return 1
    # All preceding identifiers are equal; the longer set has higher precedence
    if len(a) < len(b):
        return -1
    if len(a) > len(b):
        return 1
    return 0


def _version_cmp(a, b):
    """Compare two Version objects per SemVer 2.0 precedence. Returns -1, 0, 1."""
    # major.minor.patch
    for x, y in zip([a.major, a.minor, a.patch], [b.major, b.minor, b.patch]):
        if x < y:
            return -1
        if x > y:
            return 1

    # prerelease
    if a.prerelease is None and b.prerelease is None:
        return 0
    if a.prerelease is None:
        return 1   # release > prerelease
    if b.prerelease is None:
        return -1  # prerelease < release
    return _compare_prerelease(a.prerelease, b.prerelease)


def _expand_caret(v):
    """Expand ^V into (lower, upper) Version bounds (upper exclusive)."""
    lower = v
    if v.major > 0:
        upper = Version(v.major + 1, 0, 0)
    elif v.minor > 0:
        upper = Version(0, v.minor + 1, 0)
    else:
        upper = Version(0, 0, v.patch + 1)
    return (lower, upper)


def _expand_tilde(v):
    """Expand ~V into (lower, upper) Version bounds (upper exclusive)."""
    lower = v
    upper = Version(v.major, v.minor + 1, 0)
    return (lower, upper)


def _satisfies_and_set(version, comparators):
    """Check if version satisfies all comparators in a single AND-set.

    Applies the npm prerelease rule: a prerelease version only satisfies
    the range if some comparator in this AND-set names a version with the
    same major.minor.patch that also has a prerelease.
    """
    # npm prerelease rule
    if version.prerelease is not None:
        has_matching_prerelease_comparator = False
        for comp in comparators:
            cv = comp[1]  # the Version object in the comparator
            if (cv.major == version.major and
                    cv.minor == version.minor and
                    cv.patch == version.patch and
                    cv.prerelease is not None):
                has_matching_prerelease_comparator = True
                break
        if not has_matching_prerelease_comparator:
            return False

    for op, cv in comparators:
        c = _version_cmp(version, cv)
        if op == "=" and c != 0:
            return False
        if op == ">" and c <= 0:
            return False
        if op == ">=" and c < 0:
            return False
        if op == "<" and c >= 0:
            return False
        if op == "<=" and c > 0:
            return False
    return True


def satisfies(version_str, range_str):
    """Check whether a version string satisfies a SemVer range string.

    Range syntax:
      - ``||`` separates OR alternatives.
      - Within each alternative, space-separated comparators are ANDed.
      - Comparators: ``=V``, ``V``, ``>V``, ``>=V``, ``<V``, ``<=V``,
        ``^V``, ``~V``.

    A prerelease version only satisfies a range if some comparator in the
    same AND-set names a version with the same major.minor.patch that also
    has a prerelease (npm rule).
    """
    version = parse(version_str)

    for alternative in range_str.split("||"):
        tokens = alternative.strip().split()
        if not tokens:
            continue

        comparators = []  # list of (op, Version)
        for token in tokens:
            if token.startswith(">="):
                comparators.append((">=", parse(token[2:])))
            elif token.startswith("<="):
                comparators.append(("<=", parse(token[2:])))
            elif token.startswith(">"):
                comparators.append((">", parse(token[1:])))
            elif token.startswith("<"):
                comparators.append(("<", parse(token[1:])))
            elif token.startswith("^"):
                lower, upper = _expand_caret(parse(token[1:]))
                comparators.append((">=", lower))
                comparators.append(("<", upper))
            elif token.startswith("~"):
                lower, upper = _expand_tilde(parse(token[1:]))
                comparators.append((">=", lower))
                comparators.append(("<", upper))
            elif token.startswith("="):
                comparators.append(("=", parse(token[1:])))
            else:
                # Bare version means exact match
                comparators.append(("=", parse(token)))

        if _satisfies_and_set(version, comparators):
            return True

    return False
```