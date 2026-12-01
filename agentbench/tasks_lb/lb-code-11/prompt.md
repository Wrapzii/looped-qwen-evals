You maintain the Python module `semver.py` shown below.

## Change request

Bring this module up to Semantic Versioning 2.0 and add range matching:

- `parse` must accept prerelease (`1.2.3-alpha.1`) and build metadata (`1.2.3+build.5`, `1.2.3-rc.1+exp`) and reject
  leading zeros in numeric identifiers (`01.2.3`, `1.2.3-alpha.01`) and empty identifiers, raising ValueError.
- Ordering (`<`, `==`, sorting) must follow SemVer precedence: prerelease < release; prerelease identifiers compared
  left to right, numeric ones numerically and lower than alphanumeric ones (ASCII order), a longer list wins when all
  preceding are equal; build metadata is ignored for precedence and equality (but kept by `str()`).
- Add `satisfies(version_str, range_str) -> bool`. A range is a space-separated AND of comparators, and `||` separates
  OR alternatives. Comparators: `=V`, `V` (same as `=`), `>V`, `>=V`, `<V`, `<=V`, `^V` and `~V`.
  `^1.2.3` means `>=1.2.3 <2.0.0`; `^0.2.3` means `>=0.2.3 <0.3.0`; `^0.0.3` means `>=0.0.3 <0.0.4`.
  `~1.2.3` means `>=1.2.3 <1.3.0`. A prerelease version only satisfies a range if some comparator in the same
  AND-set names a version with the same major.minor.patch that also has a prerelease (npm rule); otherwise it is
  excluded even if it is numerically within bounds.

## Current `semver.py`

```python
"""Semantic version parsing and comparison."""
import functools
import re

__all__ = ["Version", "parse"]

_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch):
        self.major, self.minor, self.patch = major, minor, patch

    def _key(self):
        return (self.major, self.minor, self.patch)

    def __eq__(self, other):
        return self._key() == other._key()

    def __lt__(self, other):
        return self._key() < other._key()

    def __hash__(self):
        return hash(self._key())

    def __str__(self):
        return f"{self.major}.{self.minor}.{self.patch}"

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
    return Version(*map(int, m.groups()))
```

## What to return

Return the COMPLETE updated `semver.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import semver`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.