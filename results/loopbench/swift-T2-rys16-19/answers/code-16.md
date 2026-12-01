

```python
"""Path pattern matching (gitignore-like)."""
import re

__all__ = ["match", "filter"]


def _segment_to_regex(pattern):
    """Convert a pattern segment to a regex string."""
    result = []
    i = 0
    while i < len(pattern):
        c = pattern[i]
        if c == '*':
            result.append('.*')
            while i < len(pattern) and pattern[i] == '*':
                i += 1
            i -= 1
        elif c == '?':
            result.append('.')
            i += 1
        elif c == '[':
            i += 1
            negate = False
            if i < len(pattern) and pattern[i] == '!':
                negate = True
                i += 1
            start = i
            while i < len(pattern) and pattern[i] != ']':
                i += 1
            if i >= len(pattern):
                # No closing ], treat [ as literal
                result.append(re.escape('['))
                continue
            class_pattern = pattern[start:i]
            if negate:
                result.append(f'[^{class_pattern}]')
            else:
                result.append(f'[{class_pattern}]')
            i += 1  # skip ]
        else:
            result.append(re.escape(c))
            i += 1
    return ''.join(result)


def _match_segment(pattern, segment):
    """Match a pattern segment against a path segment."""
    regex = _segment_to_regex(pattern)
    return re.fullmatch(regex, segment) is not None


def _match_segments(pattern_segs, path_segs):
    """Match pattern segments against path segments, handling **."""
    if not pattern_segs:
        return not path_segs
    if not path_segs:
        return False

    ps = pattern_segs[0]
    if ps == '**':
        for i in range(len(path_segs) + 1):
            if _match_segments(pattern_segs[1:], path_segs[i:]):
                return True
        return False
    else:
        if not _match_segment(ps, path_segs[0]):
            return False
        return _match_segments(pattern_segs[1:], path_segs[1:])


def _match_pattern(pattern, path):
    """Match a pattern against a path. Returns True if pattern matches."""
    # Remove leading /
    if pattern.startswith('/'):
        pattern = pattern[1:]

    # Check for trailing /
    trailing_slash = pattern.endswith('/')
    if trailing_slash:
        pattern = pattern[:-1]

    if not pattern:
        return False

    has_slash = '/' in pattern

    if not has_slash:
        # Single segment: match against segments of the path
        segments = path.split('/')
        if trailing_slash:
            # Match proper ancestors only (not the last segment)
            for i in range(len(segments) - 1):
                if _match_segment(pattern, segments[i]):
                    return True
            return False
        else:
            # Match any segment (path itself or under a matching directory)
            for seg in segments:
                if _match_segment(pattern, seg):
                    return True
            return False
    else:
        # Multi-segment: anchored at root
        pattern_segments = pattern.split('/')
        path_segments = path.split('/')

        # If the last segment is **, it must match at least one segment
        # (i.e., the path must be strictly under the matched prefix)
        ends_with_starstar = pattern_segments[-1] == '**'

        if trailing_slash or ends_with_starstar:
            # Must match a proper prefix (not the full path)
            for i in range(1, len(path_segments)):
                if _match_segments(pattern_segments, path_segments[:i]):
                    return True
            return False
        else:
            # Match any prefix (including full path)
            for i in range(len(path_segments) + 1):
                if _match_segments(pattern_segments, path_segments[:i]):
                    return True
            return False


def match(pattern, path):
    """Return True if pattern matches path."""
    return _match_pattern(pattern, path)


def filter(paths, patterns):
    """Return paths not ignored, in input order."""
    out = []
    for p in paths:
        ignored = False
        for pat in patterns:
            if not pat or pat.startswith("#"):
                continue
            neg = pat.startswith("!")
            if neg:
                pat = pat[1:]
            if _match_pattern(pat, p):
                ignored = not neg
        if not ignored:
            out.append(p)
    return out
```