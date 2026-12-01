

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

    # DP or backtracking; use iterative backtracking with memo via recursion
    # Since segments are typically short, simple recursion is fine.
    def dp(pi, si):
        if pi == n:
            return si == m
        c = pattern[pi]
        if c == '*':
            # * matches zero or more chars
            # try matching zero chars (advance pattern) or one char (advance segment)
            if dp(pi + 1, si):
                return True
            if si < m and dp(pi, si + 1):
                return True
            return False
        elif c == '?':
            if si < m:
                return dp(pi + 1, si + 1)
            return False
        elif c == '[':
            # find closing ]
            j = pi + 1
            negate = False
            if j < n and pattern[j] == '!':
                negate = True
                j += 1
            # find the closing bracket
            end = j
            while end < n and pattern[end] != ']':
                end += 1
            if end >= n:
                # no closing bracket, treat [ as literal
                if si < m and segment[si] == c:
                    return dp(pi + 1, si + 1)
                return False
            # character class from j to end-1
            if si < m:
                ch = segment[si]
                matched = False
                k = j
                while k < end:
                    # check for range like a-z
                    if k + 2 < end and pattern[k + 1] == '-':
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
                if matched:
                    return dp(pi + end + 1, si + 1)
                return False
            else:
                return False
        else:
            # literal character
            if si < m and segment[si] == c:
                return dp(pi + 1, si + 1)
            return False

    # Use memoization for efficiency
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def dp2(pi, si):
        if pi == n:
            return si == m
        c = pattern[pi]
        if c == '*':
            if dp2(pi + 1, si):
                return True
            if si < m and dp2(pi, si + 1):
                return True
            return False
        elif c == '?':
            if si < m:
                return dp2(pi + 1, si + 1)
            return False
        elif c == '[':
            j = pi + 1
            negate = False
            if j < n and pattern[j] == '!':
                negate = True
                j += 1
            end = j
            while end < n and pattern[end] != ']':
                end += 1
            if end >= n:
                if si < m and segment[si] == c:
                    return dp2(pi + 1, si + 1)
                return False
            if si < m:
                ch = segment[si]
                matched = False
                k = j
                while k < end:
                    if k + 2 < end and pattern[k + 1] == '-':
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
                if matched:
                    return dp2(pi + end + 1, si + 1)
                return False
            else:
                return False
        else:
            if si < m and segment[si] == c:
                return dp2(pi + 1, si + 1)
            return False

    return dp2(0, 0)


def _match_pattern(pattern, path):
    """Match a full pattern against a full path.

    Returns True if the pattern matches the path.
    Handles ** segments, anchoring, and trailing /.
    """
    # Remove trailing / for matching purposes (directory marker handled in filter)
    pattern = pattern.rstrip('/')
    if not pattern:
        return False

    # Determine if anchored
    # A pattern containing / (other than trailing) is anchored at root.
    # A pattern without / matches against the last segment at any depth.
    has_slash = '/' in pattern
    if has_slash:
        # anchored: remove leading /
        if pattern.startswith('/'):
            pattern = pattern[1:]
        # Split into segments
        pat_segs = pattern.split('/')
        path_segs = path.split('/')
        return _match_anchored(pat_segs, path_segs)
    else:
        # Not anchored: match against last segment at any depth
        # Also matches all paths under a matching directory
        path_segs = path.split('/')
        # Check if any segment matches the pattern
        # The pattern matches the last segment, OR any ancestor directory
        # "Any pattern also matches all paths under a matching directory"
        # So if the pattern matches ANY segment in the path, it's a match.
        for seg in path_segs:
            if _match_segment(pattern, seg):
                return True
        return False


def _match_anchored(pat_segs, path_segs):
    """Match anchored pattern segments against path segments.

    Handles ** as a whole segment matching zero or more segments.
    """
    # Use DP: (pi, si) -> bool
    # pi: index in pat_segs, si: index in path_segs
    n = len(pat_segs)
    m = len(path_segs)

    from functools import lru_cache

    @lru_cache(maxsize=None)
    def dp(pi, si):
        if pi == n:
            return si == m
        if pat_segs[pi] == '**':
            # ** matches zero or more segments
            # Try zero: advance pattern
            if dp(pi + 1, si):
                return True
            # Try one or more: advance path
            if si < m and dp(pi, si + 1):
                return True
            return False
        else:
            if si < m:
                if _match_segment(pat_segs[pi], path_segs[si]):
                    return dp(pi + 1, si + 1)
            return False

    return dp(0, 0)


def match(pattern, path):
    """Match a pattern against a path.

    Returns True if the pattern matches the path.
    """
    if not pattern:
        return False
    return _match_pattern(pattern, path)


def filter(paths, patterns):
    """Filter paths based on patterns.

    Returns paths NOT ignored, in input order.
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
            if not pat:
                continue
            # Check if pattern matches path
            # Trailing / means directory: matches any proper ancestor directory
            # Any pattern also matches all paths under a matching directory

            # First, check if the pattern (without trailing /) matches the path directly
            if match(pat, p):
                ignored = not neg
                continue

            # Check if pattern matches any proper ancestor directory
            # This handles: trailing / (directory) and "matches all paths under"
            # For a path like "build/a.o", ancestors are "build"
            # For a path like "src/build/x", ancestors are "src", "src/build"
            path_segs = p.split('/')
            # Proper ancestors: all prefixes of the path (excluding the full path)
            for i in range(1, len(path_segs)):
                ancestor = '/'.join(path_segs[:i])
                if match(pat, ancestor):
                    ignored = not neg
                    break
            # If we found a match in ancestors, we've set ignored
            # If no match at all, ignored remains as-is (False for new path)

        if not ignored:
            out.append(p)
    return out
```