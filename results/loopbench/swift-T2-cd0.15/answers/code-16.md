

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
                if si < m and segment[si] == '[':
                    return dp(pi + 1, si + 1)
                return False
            # collect characters in the class
            if si < m:
                ch = segment[si]
                found = False
                k = j
                while k < end:
                    # check for range like a-z
                    if k + 2 < end and pattern[k + 1] == '-':
                        lo = pattern[k]
                        hi = pattern[k + 2]
                        if lo <= ch <= hi:
                            found = True
                            break
                        k += 3
                    else:
                        if ch == pattern[k]:
                            found = True
                            break
                        k += 1
                if found != negate:
                    return dp(pi + end + 1, si + 1)
                return False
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
                if si < m and segment[si] == '[':
                    return dp2(pi + 1, si + 1)
                return False
            if si < m:
                ch = segment[si]
                found = False
                k = j
                while k < end:
                    if k + 2 < end and pattern[k + 1] == '-':
                        lo = pattern[k]
                        hi = pattern[k + 2]
                        if lo <= ch <= hi:
                            found = True
                            break
                        k += 3
                    else:
                        if ch == pattern[k]:
                            found = True
                            break
                        k += 1
                if found != negate:
                    return dp2(pi + end + 1, si + 1)
                return False
            return False
        else:
            if si < m and segment[si] == c:
                return dp2(pi + 1, si + 1)
            return False

    return dp2(0, 0)


def _match_pattern(pattern, path):
    """Core matching: does `pattern` match `path`?

    - pattern without '/' (other than trailing) matches last segment at any depth.
    - pattern with '/' is anchored at root (leading '/' ignored).
    - '**' as a whole segment matches zero or more segments.
    - Trailing '/' means directory: matches any proper ancestor directory.
    - Any pattern also matches all paths under a matching directory.
    """
    # Normalize: remove leading '/'
    if pattern.startswith('/'):
        pattern = pattern[1:]

    # Check if pattern has a trailing '/' (directory marker)
    is_dir_pattern = pattern.endswith('/')
    if is_dir_pattern:
        pattern = pattern[:-1]

    # Determine if pattern contains '/' (anchored) or not (matches last segment)
    has_slash = '/' in pattern

    path_segments = path.split('/')
    pattern_segments = pattern.split('/')

    if not has_slash:
        # Pattern without '/': match against last segment at any depth,
        # AND also match all paths under a matching directory.
        # "Any pattern also matches all paths under a matching directory"
        # So if the pattern matches any segment in the path, it matches.
        # Actually, re-reading: "A pattern WITHOUT any / (other than a trailing one)
        # matches against the last segment of the path at any depth"
        # And "Any pattern also matches all paths under a matching directory"
        # So for a pattern like "docs", it matches "docs" and "docs/a.md".
        # For "*.log", it matches "x/y/z.log" (last segment).
        # Does "*.log" match "x/y/z.log/sub"? The last segment is "sub", not matching "*.log".
        # But "any pattern also matches all paths under a matching directory" -
        # if "*.log" matched a directory, it would match paths under it.
        # Since "*.log" matches the last segment, and if that last segment is a directory,
        # then paths under it would match.
        # So: match if pattern matches ANY segment in the path? No - "matches against
        # the last segment of the path at any depth".
        # I think the rule is: match the last segment. And separately, if the pattern
        # matches a directory (i.e., some segment), then all paths under that directory
        # match.
        # Let me re-read: "A pattern WITHOUT any / (other than a trailing one) matches
        # against the last segment of the path at any depth (*.log matches x/y/z.log)."
        # "Any pattern also matches all paths under a matching directory (docs excludes
        # docs/a.md)."
        # So "docs" matches "docs" (last segment is "docs") and "docs/a.md" (because
        # "docs" matches the directory "docs", and "docs/a.md" is under it).
        # For "*.log" matching "x/y/z.log": last segment "z.log" matches "*.log". ✓
        # For "*.log" matching "x/y/z.log/sub": last segment is "sub", doesn't match.
        # But is "z.log" a matching directory? If z.log is a directory, then yes.
        # In our string-based matching, we don't know if it's a directory or file.
        # The rule says "matches all paths under a matching directory". So if the
        # pattern matches a segment, and the path has more segments after it, it matches.
        # So effectively: pattern matches if it matches ANY segment in the path.
        # Wait, that would mean "*.log" matches "x/y/z.log/sub" because "z.log" matches.
        # Let me think about this differently.
        # 
        # I think the correct interpretation is:
        # - The pattern matches the path if it matches the last segment, OR
        # - The pattern matches any prefix of the path (i.e., the path is under a
        #   directory that matches the pattern).
        #
        # So for pattern "docs" and path "docs/a.md":
        #   Last segment "a.md" doesn't match "docs".
        #   But "docs" is a prefix of the path, so it matches.
        #
        # For pattern "*.log" and path "x/y/z.log":
        #   Last segment "z.log" matches "*.log". ✓
        #
        # For pattern "*.log" and path "x/y/z.log/sub":
        #   Last segment "sub" doesn't match "*.log".
        #   Is "*.log" a prefix? No, "*.log" is not a prefix of "x/y/z.log/sub".
        #   So it doesn't match.
        #
        # This makes sense! A pattern matches if:
        # 1. It matches the last segment, OR
        # 2. The path starts with a segment that matches the pattern (i.e., the path
        #    is under a directory matching the pattern).

        # Check if pattern matches last segment
        if _match_segment(pattern, path_segments[-1]):
            return True

        # Check if pattern matches any prefix (path is under matching directory)
        for i in range(len(path_segments)):
            if _match_segment(pattern, path_segments[i]):
                return True

        return False
    else:
        # Pattern contains '/': anchored at root
        # Match segment by segment, handling '**'
        return _match_anchored(pattern_segments, path_segments, is_dir_pattern)


def _match_anchored(pattern_segments, path_segments, is_dir_pattern):
    """Match anchored pattern (contains '/') against path segments.

    '**' as a whole segment matches zero or more segments.
    If is_dir_pattern, match any proper ancestor (not the path itself).
    Also match all paths under a matching directory.
    """
    # We need to check if the pattern matches the path or any prefix of the path.
    # For a directory pattern (trailing '/'), it should NOT match the path itself
    # but should match proper ancestors.
    # For a non-directory pattern, it matches the path if the full pattern matches,
    # AND it matches paths under a matching directory.

    def _match_from(pi, si):
        """Can pattern_segments[pi:] match path_segments[si:]?"""
        if pi == len(pattern_segments):
            return si == len(path_segments)
        if si == len(path_segments):
            # No more path segments; remaining pattern segments must all be '**'
            for k in range(pi, len(pattern_segments)):
                if pattern_segments[k] != '**':
                    return False
            return True

        ps = pattern_segments[pi]
        if ps == '**':
            # ** matches zero or more segments
            # Try matching zero segments (advance pattern)
            if _match_from(pi + 1, si):
                return True
            # Try matching one or more segments (advance path)
            for k in range(si, len(path_segments)):
                if _match_from(pi + 1, k + 1):
                    return True
            return False
        else:
            if _match_segment(ps, path_segments[si]):
                return _match_from(pi + 1, si + 1)
            return False

    # Check full match
    full_match = _match_from(0, 0)

    if is_dir_pattern:
        # Directory pattern: matches proper ancestor directories, not the path itself.
        # So we need the pattern to match a proper prefix of the path.
        # i.e., there exists k < len(path_segments) such that pattern matches
        # path_segments[:k]
        for k in range(1, len(path_segments)):
            if _match_prefix(pattern_segments, path_segments[:k]):
                return True
        return False
    else:
        # Non-directory: matches if full match OR path is under a matching directory
        if full_match:
            return True
        # Check if pattern matches a proper prefix (path is under matching dir)
        for k in range(1, len(path_segments)):
            if _match_prefix(pattern_segments, path_segments[:k]):
                return True
        return False


def _match_prefix(pattern_segments, prefix_segments):
    """Can pattern_segments match exactly prefix_segments?"""
    def _mf(pi, si):
        if pi == len(pattern_segments):
            return si == len(prefix_segments)
        if si == len(prefix_segments):
            for k in range(pi, len(pattern_segments)):
                if pattern_segments[k] != '**':
                    return False
            return True
        ps = pattern_segments[pi]
        if ps == '**':
            if _mf(pi + 1, si):
                return True
            for k in range(si, len(prefix_segments)):
                if _mf(pi + 1, k + 1):
                    return True
            return False
        else:
            if _match_segment(ps, prefix_segments[si]):
                return _mf(pi + 1, si + 1)
            return False

    return _mf(0, 0)


def match(pattern, path):
    """Return True if `pattern` matches `path`."""
    if not pattern:
        return False
    return _match_pattern(pattern, path)


def filter(paths, patterns):
    """Return paths not ignored, in input order.

    Patterns applied in order, last match wins.
    Patterns starting with '!' re-include.
    Blank patterns and patterns starting with '#' are skipped.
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