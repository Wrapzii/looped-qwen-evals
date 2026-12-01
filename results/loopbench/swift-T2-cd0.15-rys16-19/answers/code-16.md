

```python
"""Path pattern matching (gitignore-like)."""
import re

__all__ = ["match", "filter"]


def _segment_to_regex(seg):
    """Convert a single path-segment pattern to a regex fragment."""
    result = []
    i = 0
    while i < len(seg):
        c = seg[i]
        if c == '*':
            result.append('.*')
            while i < len(seg) and seg[i] == '*':
                i += 1
        elif c == '?':
            result.append('[^/]')
            i += 1
        elif c == '[':
            end = seg.find(']', i + 1)
            if end == -1:
                result.append(r'\[')
                i += 1
            else:
                inner = seg[i + 1:end]
                if inner.startswith('!'):
                    inner = '^' + inner[1:]
                result.append('[' + inner + ']')
                i = end + 1
        else:
            result.append(re.escape(c))
            i += 1
    return ''.join(result)


def _pattern_to_regex(pattern):
    """Convert a full pattern (containing /) to an anchored regex."""
    segments = pattern.split('/')

    parts = []
    i = 0
    while i < len(segments):
        seg = segments[i]
        if seg == '**':
            if i == 0 and i == len(segments) - 1:
                parts.append('.*')
            elif i == 0:
                parts.append('(.+/)?')
            elif i == len(segments) - 1:
                parts.append('/.+')
            else:
                parts.append('(/[^/]+)*/')
        else:
            if i > 0:
                if segments[i - 1] != '**':
                    parts.append('/')
            parts.append(_segment_to_regex(seg))
        i += 1

    return '^' + ''.join(parts) + '$'


def match(pattern, path):
    """Check whether a gitignore-like pattern matches a path."""
    if not pattern:
        return False

    trailing_slash = pattern.endswith('/')
    if trailing_slash:
        pattern = pattern[:-1]

    if pattern.startswith('/'):
        pattern = pattern[1:]

    if not pattern:
        return False

    # Special case: ** as the entire pattern
    if pattern == '**':
        if trailing_slash:
            return len(path.split('/')) > 1
        return True

    has_slash = '/' in pattern

    if not has_slash:
        # Pattern without '/': match last segment OR path is under pattern/
        regex = _segment_to_regex(pattern)
        path_segments = path.split('/')

        last_match = re.fullmatch(regex, path_segments[-1]) is not None
        prefix_match = path.startswith(pattern + '/')

        if trailing_slash:
            # Must be a proper ancestor, not the path itself
            if last_match and len(path_segments) > 1:
                return True
            return prefix_match
        else:
            return last_match or prefix_match
    else:
        # Pattern with '/': anchored at root
        regex = _pattern_to_regex(pattern)

        # Exact match
        if re.fullmatch(regex, path) is not None:
            if trailing_slash:
                return False
            return True

        # Match a proper ancestor directory
        path_segments = path.split('/')
        for i in range(1, len(path_segments)):
            ancestor = '/'.join(path_segments[:i])
            if re.fullmatch(regex, ancestor) is not None:
                return True

        return False


def filter(paths, patterns):
    """Return paths NOT ignored, in input order. Last matching pattern wins."""
    out = []
    for p in paths:
        ignored = False
        for pat in patterns:
            if not pat or pat.startswith("#"):
                continue
            neg = pat.startswith("!")
            if neg:
                pat = pat[1:]
            if match(pat, p):
                ignored = not neg
        if not ignored:
            out.append(p)
    return out
```