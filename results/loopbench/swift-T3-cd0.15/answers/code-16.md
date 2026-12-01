

```python
"""Path pattern matching (gitignore-like)."""

__all__ = ["match", "filter"]


def _compile_segment(seg):
    """Compile a single path segment (no '/') into a regex pattern."""
    i = 0
    n = len(seg)
    parts = []
    while i < n:
        c = seg[i]
        if c == '*':
            parts.append('[^/]*')
            i += 1
        elif c == '?':
            parts.append('[^/]')
            i += 1
        elif c == '[':
            j = i + 1
            negate = False
            if j < n and seg[j] == '!':
                negate = True
                j += 1
            if j < n and seg[j] == ']':
                j += 1
            while j < n and seg[j] != ']':
                j += 1
            if j < n:
                inner = seg[i + 1 + (1 if negate else 0):j]
                if negate:
                    parts.append(f'[^{inner}]')
                else:
                    parts.append(f'[{inner}]')
                i = j + 1
            else:
                parts.append(re.escape('['))
                i += 1
        else:
            parts.append(re.escape(c))
            i += 1
    return ''.join(parts)


import re


def _compile_pattern(pattern):
    """
    Compile a gitignore-like pattern into a regex.
    Returns (regex, has_trailing_slash)
    """
    has_trailing_slash = pattern.endswith('/')
    if has_trailing_slash:
        pattern = pattern[:-1]

    # Remove leading '/'
    if pattern.startswith('/'):
        pattern = pattern[1:]

    segments = pattern.split('/')
    has_slash = len(segments) > 1 or pattern != segments[0]

    # Build regex
    if not has_slash:
        # No '/' in pattern: match against last segment at any depth
        seg_re = _compile_segment(segments[0])
        if has_trailing_slash:
            # Directory pattern: match any path under a directory with this name
            # i.e., <seg>/... (at least one more segment)
            regex = f'^(?:.+/)?{seg_re}/.+/'
        else:
            # Match last segment, or any path under a directory with this name
            # i.e., <seg> or <seg>/... or .../<seg> or .../<seg>/...
            regex = f'^(?:.+/)?{seg_re}(?:/.*)?$'
    else:
        # Contains '/': anchored at root
        parts = []
        for i, seg in enumerate(segments):
            if seg == '**':
                # ** matches zero or more segments
                # a/**/b matches a/b, a/x/b, a/x/y/b
                # **/x matches x at any depth
                # a/** matches everything under a (but not a itself)
                if i == 0 and i == len(segments) - 1:
                    # ** alone: match everything
                    parts.append('.*')
                elif i == 0:
                    # leading **/: match zero or more segments before next
                    parts.append('(?:[^/]+/)*')
                elif i == len(segments) - 1:
                    # trailing /**: match everything under (at least one more segment)
                    parts.append('.*')
                else:
                    # middle a/**/b: match zero or more segments
                    parts.append('(?:[^/]+/)*')
            else:
                parts.append(_compile_segment(seg))

        regex = '^' + '/'.join(parts) + '$'
        if has_trailing_slash:
            # Directory: match the path itself as a directory prefix
            # i.e., pattern/... 
            regex = '^' + '/'.join(parts) + '/.+$'

    return re.compile(regex), has_trailing_slash


def match(pattern, path):
    """
    Check if a path matches a gitignore-like pattern.
    Returns True if the path matches.
    """
    if not pattern:
        return False

    # Handle trailing slash: pattern matches any proper ancestor directory
    has_trailing_slash = pattern.endswith('/')
    if has_trailing_slash:
        # Remove trailing slash for matching, then check ancestors
        pat = pattern[:-1]
        # Check if any proper ancestor directory matches
        parts = path.split('/')
        for i in range(1, len(parts)):
            ancestor = '/'.join(parts[:i])
            if _match_core(pat, ancestor):
                return True
        return False
    else:
        return _match_core(pattern, path)


def _match_core(pattern, path):
    """Core matching without trailing slash handling."""
    if not pattern:
        return False

    # Remove leading '/'
    if pattern.startswith('/'):
        pattern = pattern[1:]

    segments = pattern.split('/')
    has_slash = len(segments) > 1

    if not has_slash:
        # No '/': match against last segment at any depth,
        # or any path under a directory with this name
        seg_re = _compile_segment(segments[0])
        # Match: path ends with this segment, OR path is under a dir with this name
        # i.e., path == seg, or path ends with /seg, or path starts with seg/, or path contains /seg/
        if re.fullmatch(seg_re, path):
            return True
        # Check if any segment in the path matches (for "under a matching directory")
        path_parts = path.split('/')
        for i, p in enumerate(path_parts):
            if re.fullmatch(seg_re, p):
                # This segment matches; if it's not the last segment,
                # the path is under a matching directory
                if i < len(path_parts) - 1:
                    return True
                # It's the last segment: already handled above
                return True
        return False
    else:
        # Contains '/': anchored at root
        parts = []
        for i, seg in enumerate(segments):
            if seg == '**':
                if i == 0 and i == len(segments) - 1:
                    parts.append('.*')
                elif i == 0:
                    parts.append('(?:[^/]+/)*')
                elif i == len(segments) - 1:
                    parts.append('.*')
                else:
                    parts.append('(?:[^/]+/)*')
            else:
                parts.append(_compile_segment(seg))

        regex = '/'.join(parts)
        return re.fullmatch(regex, path) is not None


def filter(paths, patterns):
    """
    Filter paths based on gitignore-like patterns.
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
            if match(pat, p):
                ignored = not neg
        if not ignored:
            out.append(p)
    return out
```