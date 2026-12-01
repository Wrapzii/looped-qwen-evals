

```python
"""Path pattern matching (gitignore-like)."""

__all__ = ["match", "filter"]


def _compile_segment(seg):
    """Compile a single path segment (no '/') into a list of token groups.

    Each token is a tuple:
      ('lit', char)
      ('any',)
      ('one',)
      ('cls', negated, chars_set)
    """
    tokens = []
    i = 0
    n = len(seg)
    while i < n:
        c = seg[i]
        if c == '*':
            tokens.append(('any',))
            i += 1
        elif c == '?':
            tokens.append(('one',))
            i += 1
        elif c == '[':
            # Find closing bracket
            j = i + 1
            negated = False
            if j < n and seg[j] == '!':
                negated = True
                j += 1
            elif j < n and seg[j] == '^':
                negated = True
                j += 1
            # Collect characters in the class
            chars = set()
            found_close = False
            while j < n:
                if seg[j] == ']' and found_close:
                    break
                if seg[j] == ']':
                    found_close = True
                    break
                # Handle ranges
                if j + 2 < n and seg[j + 1] == '-':
                    lo = seg[j]
                    hi = seg[j + 2]
                    for code in range(ord(lo), ord(hi) + 1):
                        chars.append(chr(code))
                    j += 3
                else:
                    chars.append(seg[j])
                    j += 1
            if found_close:
                tokens.append(('cls', negated, chars))
                i = j + 1
            else:
                # No closing bracket, treat '[' as literal
                tokens.append(('lit', c))
                i += 1
        else:
            tokens.append(('lit', c))
            i += 1
    return tokens


def _match_segment(tokens, s):
    """Match a compiled token list against a string s (no '/' in s)."""
    # Use a simple DP / backtracking approach
    # Since 'any' can match multiple chars, we need backtracking
    def dp(ti, si):
        if ti == len(tokens):
            return si == len(s)
        tok = tokens[ti]
        if si == len(s):
            # Only 'any' can match empty
            if tok[0] == 'any':
                return dp(ti + 1, si)
            return False
        c = s[si]
        if c == '/':
            return False
        if tok[0] == 'lit':
            if c == tok[1]:
                return dp(ti + 1, si + 1)
            return False
        elif tok[0] == 'one':
            return dp(ti + 1, si + 1)
        elif tok[0] == 'cls':
            _, negated, chars = tok
            if negated:
                if c not in chars:
                    return dp(ti + 1, si + 1)
            else:
                if c in chars:
                    return dp(ti + 1, si + 1)
            return False
        elif tok[0] == 'any':
            # Can match 0 or more chars
            return dp(ti + 1, si) or dp(ti, si + 1)
        return False

    # Memoized DP
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def dp2(ti, si):
        if ti == len(tokens):
            return si == len(s)
        tok = tokens[ti]
        if si == len(s):
            if tok[0] == 'any':
                return dp2(ti + 1, si)
            return False
        c = s[si]
        if c == '/':
            return False
        if tok[0] == 'lit':
            if c == tok[1]:
                return dp2(ti + 1, si + 1)
            return False
        elif tok[0] == 'one':
            return dp2(ti + 1, si + 1)
        elif tok[0] == 'cls':
            _, negated, chars = tok
            if negated:
                if c not in chars:
                    return dp2(ti + 1, si + 1)
            else:
                if c in chars:
                    return dp2(ti + 1, si + 1)
            return False
        elif tok[0] == 'any':
            return dp2(ti + 1, si) or dp2(ti, si + 1)
        return False

    return dp2(0, 0)


def _match_pattern(pattern, path):
    """Core matching: does pattern match path?

    Returns True if pattern matches path.
    Handles:
      - ** as whole segment
      - * and ? within segments
      - [abc], [a-z], [!abc] character classes
      - Patterns without / match last segment
      - Patterns with / are anchored at root
    """
    # Normalize: remove leading '/'
    if pattern.startswith('/'):
        pattern = pattern[1:]

    # Check if pattern contains '/' (after removing leading '/')
    has_slash = '/' in pattern

    if not has_slash:
        # Match against last segment of path
        path_segments = path.split('/')
        last_segment = path_segments[-1]
        tokens = _compile_segment(pattern)
        return _match_segment(tokens, last_segment)
    else:
        # Anchored at root: split into segments
        pat_segments = pattern.split('/')
        path_segments = path.split('/')

        # Match segment by segment, handling **
        return _match_segments(pat_segments, path_segments, 0, 0)


def _match_segments(pat_segs, path_segs, pi, si):
    """Match pattern segments against path segments, handling **."""
    if pi == len(pat_segs):
        return si == len(path_segs)

    pseg = pat_segs[pi]

    if pseg == '**':
        # ** matches zero or more segments
        # Try matching remaining pattern against remaining path segments
        # (zero segments consumed by **)
        for k in range(si, len(path_segs) + 1):
            if _match_segments(pat_segs, path_segs, pi + 1, k):
                return True
        return False
    else:
        if si >= len(path_segs):
            return False
        psegs = _compile_segment(pseg)
        if _match_segment(psegs, path_segs[si]):
            return _match_segments(pat_segs, path_segs, pi + 1, si + 1)
        return False


def match(pattern, path):
    """Check if pattern matches path.

    Returns True if the pattern matches the path.
    """
    if not pattern:
        return False
    return _match_pattern(pattern, path)


def _matches_including_ancestors(pattern, path):
    """Check if pattern matches path or any ancestor of path.

    For trailing '/' patterns: matches any proper ancestor directory.
    For other patterns: matches path itself or any ancestor directory.
    """
    if pattern.endswith('/'):
        # Directory pattern: match proper ancestor directories
        # The pattern without trailing '/' should match an ancestor
        dir_pattern = pattern[:-1]
        # Get all proper ancestor directories
        parts = path.split('/')
        # Proper ancestors: all prefixes except the full path
        for i in range(1, len(parts)):
            ancestor = '/'.join(parts[:i])
            if _match_pattern(dir_pattern, ancestor):
                return True
        return False
    else:
        # Match path itself or any ancestor
        if _match_pattern(pattern, path):
            return True
        parts = path.split('/')
        for i in range(1, len(parts)):
            ancestor = '/'.join(parts[:i])
            if _match_pattern(pattern, ancestor):
                return True
        return False


def filter(paths, patterns):
    """Filter paths based on patterns.

    Returns paths NOT ignored, in input order.
    Patterns are applied in order, last match wins.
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
            if not pat:
                continue
            if _matches_including_ancestors(pat, p):
                ignored = not neg
        if not ignored:
            out.append(p)
    return out
```