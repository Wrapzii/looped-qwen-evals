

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
    # Since segments can be long, use a simple recursive with memoization
    from functools import lru_cache

    @lru_cache(maxsize=None)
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
            # collect the class characters
            cls = pattern[j:end]
            if si < m:
                ch = segment[si]
                if negate:
                    matched = ch in cls
                    if not matched:
                        return dp(end + 1, si + 1)
                else:
                    if ch in cls:
                        return dp(end + 1, si + 1)
                return False
            return False
        else:
            if si < m and segment[si] == c:
                return dp(pi + 1, si + 1)
            return False

    return dp(0, 0)


def _match_anchored(pattern, path):
    """Match an anchored pattern (contains '/') against a full path.

    pattern and path use '/' as separator.
    ** as a whole segment matches zero or more segments.
    """
    # Split into segments
    pat_segs = pattern.split('/')
    path_segs = path.split('/')

    # Use DP: dp[i][j] = can match pat_segs[i:] with path_segs[j:]
    n = len(pat_segs)
    m = len(path_segs)

    # dp[i][j]: can pat_segs[i:] match path_segs[j:]?
    # Base: if i == n, need j == m
    # If pat_segs[i] == '**': it can match 0 or more segments
    #   dp[i][j] = dp[i+1][j] (zero segments) or if j < m, dp[i][j+1] (one more segment)
    # Else: need j < m and _match_segment(pat_segs[i], path_segs[j]) and dp[i+1][j+1]

    # Use 2D DP
    # dp[i][j] for i in 0..n, j in 0..m
    dp = [[False] * (m + 1) for _ in range(n + 1)]
    dp[n][m] = True

    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            if pat_segs[i] == '**':
                # zero segments: dp[i+1][j]
                # one or more: dp[i][j+1]
                dp[i][j] = dp[i + 1][j] or (j < m and dp[i][j + 1])
            else:
                if j < m and _match_segment(pat_segs[i], path_segs[j]):
                    dp[i][j] = dp[i + 1][j + 1]
                else:
                    dp[i][j] = False

    return dp[0][0]


def match(pattern, path):
    """Match a gitignore-like pattern against a path.

    Returns True if the pattern matches the path.
    """
    # Normalize: remove leading '/'
    if pattern.startswith('/'):
        pattern = pattern[1:]

    # Check if pattern has a trailing '/'
    trailing_slash = pattern.endswith('/')
    if trailing_slash:
        pattern = pattern[:-1]

    # Determine if pattern is anchored (contains '/')
    has_slash = '/' in pattern

    if not has_slash:
        # Match against last segment at any depth
        # Also matches all paths under a matching directory
        # The pattern matches the last segment of the path
        # OR the pattern matches any ancestor directory (for "under" matching)
        # Actually: "Any pattern also matches all paths under a matching directory"
        # So if pattern matches any segment in the path (as a directory), it matches.
        # Wait, re-reading: "A pattern WITHOUT any / (other than a trailing one) matches 
        # against the last segment of the path at any depth (*.log matches x/y/z.log)."
        # "Any pattern also matches all paths under a matching directory (docs excludes docs/a.md)."
        # So for unanchored patterns: match if pattern matches the last segment,
        # OR if pattern matches any ancestor directory segment.
        # Actually, "under a matching directory" means if the pattern matches a 
        # directory in the path, all files under it match.
        # For unanchored: check if pattern matches any segment in the path.
        # Because if it matches a directory segment, the path is under that directory.
        # And if it matches the last segment, it's a direct match.
        # So: match if any segment in the path matches the pattern.
        path_segs = path.split('/')
        for seg in path_segs:
            if _match_segment(pattern, seg):
                return True
        return False
    else:
        # Anchored: match the full path
        return _match_anchored(pattern, path)


def filter(paths, patterns):
    """Filter paths based on gitignore-like patterns.

    Returns paths NOT ignored, in input order.
    Patterns are applied in order; last match wins.
    A pattern starting with '!' re-includes.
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
            # Check if pattern matches path
            # Trailing '/' means directory: matches any proper ancestor directory
            # and does NOT match the path itself.
            if pat.endswith('/'):
                # Directory pattern: match if any proper ancestor directory matches
                # Proper ancestor: all directories strictly above the file
                # e.g. for "build/a.o", proper ancestors are "build"
                # For "src/build/x", proper ancestors are "src", "src/build"
                # The pattern (without trailing /) should match one of these ancestors.
                pat_dir = pat[:-1]  # remove trailing /
                # Get proper ancestor directories
                # Path segments: the file is the last segment, directories are before
                path_segs = p.split('/')
                # Proper ancestors: all prefix directories (excluding the full path)
                # For a file "a/b/c.txt", ancestors are "a", "a/b"
                # For a directory "a/b/", ancestors are "a"
                # We check if pat_dir matches any proper ancestor
                matched = False
                for i in range(1, len(path_segs)):
                    ancestor = '/'.join(path_segs[:i])
                    if match(pat_dir, ancestor):
                        matched = True
                        break
                if matched:
                    ignored = not neg
            else:
                if match(pat, p):
                    ignored = not neg
        if not ignored:
            out.append(p)
    return out
```