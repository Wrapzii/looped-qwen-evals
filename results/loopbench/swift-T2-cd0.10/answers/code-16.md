

```python
"""Path pattern matching (gitignore-like)."""

__all__ = ["match", "filter"]


def _match_segment(pattern, segment):
    """Match a single path segment (no '/') against a pattern (no '/').

    Supports:
      *  - any run of characters (including empty)
      ?  - exactly one character
      [abc], [a-z], [!abc] - character classes
    """
    i = 0  # pattern index
    n = len(pattern)
    m = len(segment)

    # Iterative backtracking to avoid recursion depth issues
    # We use a stack of (pattern_idx, segment_idx) for backtracking
    # But since * is the only quantifier, we can use a simpler approach:
    # When we hit *, we try matching the rest of the pattern at every position.

    def _match_from(pi, si):
        while pi < n:
            c = pattern[pi]
            if c == '*':
                # Try matching the rest of the pattern starting from si, si+1, ...
                # First try matching 0 chars (i.e., skip the *)
                if _match_from(pi + 1, si):
                    return True
                # Then try matching 1, 2, ... chars
                for k in range(si, m):
                    if _match_from(pi + 1, k + 1):
                        return True
                return False
            elif c == '?':
                if si >= m:
                    return False
                pi += 1
                si += 1
            elif c == '[':
                if si >= m:
                    return False
                # Parse the character class
                j = pi + 1
                negate = False
                if j < n and pattern[j] == '!':
                    negate = True
                    j += 1
                # Find the closing ]
                start = j
                while j < n and pattern[j] != ']':
                    j += 1
                if j >= n:
                    # No closing ], treat [ as literal
                    if segment[si] != c:
                        return False
                    pi += 1
                    si += 1
                else:
                    # We have a class from start to j-1
                    ch = segment[si]
                    matched = False
                    k = start
                    while k < j:
                        # Check for range like a-z
                        if k + 2 < j and pattern[k + 1] == '-':
                            lo = pattern[k]
                            hi = pattern[k + 2]
                            if lo <= ch <= hi:
                                matched = True
                                break
                            k += 3
                        else:
                            if ch == pattern[k]:
                                matched = True
                                break
                            k += 1
                    if negate:
                        matched = not matched
                    if not matched:
                        return False
                    pi = j + 1
                    si += 1
            else:
                if si >= m or segment[si] != c:
                    return False
                pi += 1
                si += 1
        return si == m

    return _match_from(0, 0)


def match(pattern, path):
    """Match a gitignore-like pattern against a path.

    Returns True if the pattern matches the path.

    Rules:
    - Paths and patterns use '/'.
    - * matches any run of characters except / (including empty).
    - ? matches one character except /.
    - [abc], [a-z], [!abc] match one non-/ character.
    - ** as a whole path segment matches zero or more segments.
    - A pattern WITHOUT any / (other than a trailing one) matches against
      the last segment of the path at any depth.
    - A pattern containing / is anchored at the root (a leading / is
      allowed and ignored).
    - A trailing / means "directory": the pattern matches a path if it
      matches any proper ancestor directory of the path, and does not
      match the path itself.
    - Any pattern also matches all paths under a matching directory.
    """
    # Normalize: remove leading /
    if pattern.startswith('/'):
        pattern = pattern[1:]

    # Check for trailing / (directory pattern)
    trailing_slash = pattern.endswith('/')
    if trailing_slash:
        pattern = pattern[:-1]

    # If pattern is empty after stripping, it matches nothing
    if not pattern:
        return False

    # Split path into segments
    path_segments = path.split('/')

    # Determine if pattern is anchored (contains /)
    # A pattern without any / (other than trailing, which we already stripped)
    # matches against the last segment at any depth.
    if '/' in pattern:
        # Anchored pattern
        pattern_segments = pattern.split('/')
        return _match_anchored(pattern_segments, path_segments, trailing_slash)
    else:
        # Non-anchored: match against last segment at any depth
        # Also matches all paths under a matching directory
        # The last segment of the path
        last = path_segments[-1]
        if _match_segment(pattern, last):
            return True
        # Also check if any ancestor directory matches (for "under a matching directory")
        # Actually, for non-anchored patterns, we just match the last segment.
        # The "under a matching directory" rule means: if the pattern matches a
        # directory name, all files under that directory are matched.
        # This is handled by checking if any segment in the path matches the pattern
        # and the path has more segments after it.
        # Wait, re-reading: "Any pattern also matches all paths under a matching directory"
        # So if pattern is "docs", it should match "docs/a.md".
        # For non-anchored patterns, we check if the pattern matches any segment
        # in the path (not just the last one), because if it matches a directory
        # segment, all paths under it should be matched.
        for i, seg in enumerate(path_segments):
            if _match_segment(pattern, seg):
                # This segment matches. If it's not the last segment,
                # then the path is under a matching directory.
                # If it IS the last segment, it's a direct match.
                return True
        return False


def _match_anchored(pattern_segments, path_segments, trailing_slash):
    """Match an anchored pattern (with /) against path segments."""
    # Handle ** segments
    # ** as a whole path segment matches zero or more segments.
    # a/**/b matches a/b, a/x/b, a/x/y/b
    # **/x matches x at any depth
    # a/** matches everything under a (but not a itself)

    # We need to match pattern_segments against path_segments.
    # ** can match 0 or more segments.

    # Use recursive/iterative matching with backtracking for **
    def _match(pi, si):
        """Match pattern_segments[pi:] against path_segments[si:]."""
        if pi == len(pattern_segments):
            # Pattern exhausted
            if trailing_slash:
                # Directory pattern: must match a proper ancestor
                # So the path must have more segments than what we matched
                # i.e., si < len(path_segments)
                return si < len(path_segments)
            else:
                # Exact match: all segments consumed
                return si == len(path_segments)

        pat = pattern_segments[pi]

        if pat == '**':
            # ** matches zero or more segments
            # Try matching 0 segments (skip **)
            if _match(pi + 1, si):
                return True
            # Try matching 1, 2, ... segments
            for k in range(si, len(path_segments)):
                if _match(pi + 1, k + 1):
                    return True
            return False
        else:
            # Regular segment
            if si >= len(path_segments):
                return False
            if not _match_segment(pat, path_segments[si]):
                return False
            return _match(pi + 1, si + 1)

    return _match(0, 0)


def filter(paths, patterns):
    """Filter paths based on gitignore-like patterns.

    Returns the paths NOT ignored, in input order.
    Patterns are applied in order, last match wins.
    A pattern starting with ! re-includes.
    Blank patterns and patterns starting with # are skipped.
    """
    out = []
    for p in paths:
        ignored = False
        for pat in patterns:
            if not pat or pat.startswith('#'):
                continue
            neg = pat.startswith('!')
            if neg:
                pat = pat[1:]
            if match(pat, p):
                ignored = not neg
        if not ignored:
            out.append(p)
    return out
```