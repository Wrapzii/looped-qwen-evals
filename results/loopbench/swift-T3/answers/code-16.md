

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
                parts.append(re.escape(c))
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
        # Handle ** segments
        parts = []
        for i, seg in enumerate(segments):
            if seg == '**':
                # ** matches zero or more segments
                # a/**/b matches a/b, a/x/b, a/x/y/b
                # **/x matches x at any depth
                # a/** matches everything under a (but not a itself)
                if i == 0 and i == len(segments) - 1:
                    # ** alone: matches everything
                    parts.append('.*')
                elif i == 0:
                    # leading **/: matches zero or more leading segments
                    parts.append('(?:[^/]+/)*')
                elif i == len(segments) - 1:
                    # trailing /**: matches everything under (but not the dir itself)
                    parts.append('.*')
                else:
                    # a/**/b: ** in the middle
                    # matches zero or more segments between a/ and /b
                    parts.append('(?:[^/]+/)*')
            else:
                parts.append(_compile_segment(seg))

        if has_trailing_slash:
            # Directory: must have at least one more segment after
            regex = f'^{"|".join(parts)}/.*/'
        else:
            regex = f'^{"|".join(parts)}$'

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
        # The pattern (without trailing /) must match a proper ancestor
        # i.e., the path must be under a directory that matches
        # For "build/" to match "build/a.o", "build" must be an ancestor of "build/a.o"
        # Proper ancestors of "build/a.o" are: "build"
        # Proper ancestors of "src/build/x" are: "src", "src/build"
        # So we check if any proper ancestor matches the pattern (without trailing /)
        pat_no_slash = pattern[:-1]
        # Get all proper ancestor directories
        parts = path.split('/')
        # Proper ancestors: all prefixes except the full path
        for i in range(1, len(parts)):
            ancestor = '/'.join(parts[:i])
            if _match_core(pat_no_slash, ancestor):
                return True
        return False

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
        # No '/': match against last segment at any depth
        # Also matches all paths under a matching directory
        seg_re = _compile_segment(segments[0])
        # Match: the last segment equals pattern, OR any ancestor directory matches
        # i.e., path ends with /<seg> or path is <seg> or path starts with <seg>/
        # Actually: "Any pattern also matches all paths under a matching directory"
        # So if the pattern matches a directory, all paths under it match.
        # For a pattern without '/', it matches the last segment.
        # "docs" matches "docs" and "docs/a.md" (paths under docs)
        # "*.log" matches "x/y/z.log" (last segment)
        # Does "*.log" match "x/y/z.log/sub"? The last segment is "sub", not matching *.log
        # But "docs" matches "docs/a.md" because "docs" is a matching directory.
        # So: match if last segment matches, OR any ancestor directory's last segment matches
        # Actually simpler: match if the path's last segment matches, OR
        # any proper ancestor's last segment matches (i.e., the pattern matches a directory in the path)

        # Check last segment
        path_parts = path.split('/')
        last = path_parts[-1]
        if re.fullmatch(seg_re, last):
            return True

        # Check if any proper ancestor directory matches (pattern matches a directory)
        # "docs" matches "docs/a.md" because "docs" is an ancestor and "docs" matches "docs"
        for i in range(1, len(path_parts)):
            ancestor_last = path_parts[i - 1]
            if re.fullmatch(seg_re, ancestor_last):
                return True

        return False
    else:
        # Contains '/': anchored at root
        # Build regex with ** handling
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

        regex = '^' + '|'.join(parts) + '$'
        # Wait, joining with | is wrong. We need to join the parts in sequence.
        # Let me rebuild: the parts should be concatenated, not alternated.
        # Actually for a/b/c, we want ^a/b/c$, not ^a|b|c$
        # Let me fix this.

        # Rebuild properly
        regex_parts = []
        for i, seg in enumerate(segments):
            if seg == '**':
                if i == 0 and i == len(segments) - 1:
                    regex_parts.append('.*')
                elif i == 0:
                    # Leading **: zero or more segments followed by /
                    # But we need to handle the joining with next segment
                    regex_parts.append('(?:[^/]+/)*')
                elif i == len(segments) - 1:
                    # Trailing **: matches everything remaining
                    regex_parts.append('.*')
                else:
                    # Middle **: zero or more segments
                    # a/**/b -> a/(?:[^/]+/)*b  but this gives a/b, a/x/b, a/x/y/b
                    # Wait: a/(?:[^/]+/)*b means a/ then zero or more "x/" then b
                    # a/ + "" + b = a/b ✓
                    # a/ + "x/" + b = a/x/b ✓
                    # a/ + "x/y/" + b = a/x/y/b ✓
                    regex_parts.append('(?:[^/]+/)*')
            else:
                regex_parts.append(_compile_segment(seg))

        # Now join: we need to insert '/' between non-** parts appropriately
        # This is tricky. Let me think differently.
        # Build the regex by walking segments and handling ** specially.

        # Alternative approach: build regex step by step
        # For each segment, if it's **, it can match zero or more full segments.
        # Let's build a list of "tokens" where each token is either a literal segment regex or a ** wildcard.

        # Actually, let me just build it carefully:
        # a/**/b: segments = ['a', '**', 'b']
        # regex should be: ^a/(?:[^/]+/)*b$  -- but wait, this requires at least the structure a/...b
        # a/b: a/ + (zero repetitions) + b = a/b ✓
        # a/x/b: a/ + x/ + b = a/x/b ✓

        # **/x: segments = ['**', 'x']
        # regex: ^(?:[^/]+/)*x$  -- matches x, a/x, a/b/x ✓

        # a/**: segments = ['a', '**']
        # regex: ^a/.+$  -- matches a/b, a/b/c but not a
        # With (?:[^/]+/)* that gives a/(?:[^/]+/)* which matches a/ (empty) -- but we want at least one segment
        # So trailing ** should be .+ (at least one char) or (?:[^/]+/.*)?  no...
        # a/** should match a/b, a/b/c but NOT a
        # So: ^a/.+$

        # Let me rebuild with proper logic:
        regex_str = ''
        for i, seg in enumerate(segments):
            if seg == '**':
                if i == 0 and i == len(segments) - 1:
                    # ** alone
                    regex_str += '.*'
                elif i == 0:
                    # Leading **
                    # Followed by more segments
                    regex_str += '(?:[^/]+/)*'
                elif i == len(segments) - 1:
                    # Trailing **
                    regex_str += '.+'
                else:
                    # Middle **
                    regex_str += '(?:[^/]+/)*'
            else:
                if regex_str:
                    # Need a separator '/'
                    # But if previous was ** (leading or middle), the ** already ends with / or we need /
                    # Leading ** produces (?:[^/]+/)* which ends with / if it matched anything
                    # But if it matched nothing (zero times), we don't want a /
                    # Hmm, this is the issue.
                    # For a/**/b: a + (?:[^/]+/)* + b
                    # If ** matches nothing: a + b = ab (wrong, should be a/b)
                    # So we need: a/(?:[^/]+/)*b  -- the / after a is always there
                    # But then if ** matches x/: a/x/b ✓, if ** matches nothing: a/b ✓
                    # So for middle **, we need the / before the ** to be explicit.

                    # Let me restructure: when we have a non-** segment followed by **,
                    # we add / then the ** pattern.
                    # When ** is followed by a non-** segment, the ** pattern (?:[^/]+/)* already includes trailing /
                    # So a + (?:[^/]+/)* + b works: a/b, a/x/b, etc.

                    # For leading ** followed by x: (?:[^/]+/)* + x = x, a/x, a/b/x ✓
                    # For a followed by trailing **: a + / + .+ = a/b, a/b/c ✓ (need explicit /)

                    # So the rule is:
                    # - If current seg is not ** and previous was not ** (or was trailing context), add /
                    # - If current seg is ** and it's trailing (last), add / before it
                    # - If current seg is ** and it's middle, the / is handled by the previous segment

                    # Let me just handle it by: always add / between segments, except ** handles its own boundaries.

                    # Simpler: let's add / before every non-first segment, and let ** patterns absorb adjacent /.

                    # Actually the cleanest: build the regex as a sequence where ** is a special token.
                    # Let me use a different strategy: convert the pattern to a regex by processing segments.

                    pass  # We'll handle below

                regex_str += _compile_segment(seg)

        # The above is getting complicated. Let me restart the regex building with a cleaner approach.
        # I'll rebuild from scratch in the function.

        # For now, let me just handle the common cases explicitly in _match_core.
        # Actually, let me rewrite _match_core more carefully.

        # I'll return False for now and fix below.
        return False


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
        # No '/': match against last segment at any depth
        seg_re = _compile_segment(segments[0])
        path_parts = path.split('/')
        last = path_parts[-1]
        if re.fullmatch(seg_re, last):
            return True
        # Check if any proper ancestor directory matches
        for i in range(1, len(path_parts)):
            ancestor_last = path_parts[i - 1]
            if re.fullmatch(seg_re, ancestor_last):
                return True
        return False
    else:
        # Contains '/': anchored at root
        # Build regex carefully
        # We'll build a list of regex fragments, handling ** specially.
        # Key insight: ** as a whole segment matches zero or more segments.
        # We'll build the regex by iterating segments.

        # Strategy: build the regex piece by piece.
        # For each segment:
        #   - If it's ** and it's the only segment: .*
        #   - If it's ** and first: (?:[^/]+/)*  [matches zero or more "seg/"]
        #   - If it's ** and last: /.*  [matches / followed by anything, i.e., at least one more segment]
        #     Wait, but we need the / to be part of the connection.
        #   - If it's ** in the middle: /(?:[^/]+/)*  [the / before is from the previous segment's connection]
        #     Hmm, let me think of it as: we're building a string.
        #
        # Let me use a different approach: convert the segment list to a regex by
        # treating ** as a wildcard that can match zero or more "segment/" units.
        #
        # For a pattern like a/**/b:
        #   We want: ^a/(?:[^/]+/)*b$
        #   This works because:
        #     a/b: a/ + (zero) + b
        #     a/x/b: a/ + x/ + b
        #     a/x/y/b: a/ + x/y/ + b
        #
        # For **/x:
        #   We want: ^(?:[^/]+/)*x$
        #   This matches: x, a/x, a/b/x
        #
        # For a/**:
        #   We want: ^a/.+$
        #   This matches: a/b, a/b/c but not a
        #
        # For **/x/**:
        #   We want: ^(?:[^/]+/)*x/.+$
        #
        # So the algorithm:
        #   Iterate through segments.
        #   If segment is **:
        #     - If it's the first and only: .*
        #     - If it's the first (and there are more): (?:[^/]+/)*
        #     - If it's the last (and there are previous): /.+
        #     - If it's in the middle: /(?:[^/]+/)*
        #   If segment is not **:
        #     - If it's the first: just the segment regex
        #     - If it's not the first: / + segment regex
        #
        # Wait, for middle **: a/**/b
        #   a is first: "a"
        #   ** is middle: "/(?:[^/]+/)*"  -> so far: "a/(?:[^/]+/)*"
        #   b is not first: "/b"  -> total: "a/(?:[^/]+/)*/b"
        #   That gives a//b for zero ** matches. Wrong!
        #
        # So for middle **, the trailing / in (?:[^/]+/)* already provides the separator.
        # So after a middle **, the next segment should NOT have a / prefix.
        #
        # Revised:
        #   - First segment (not **): just seg_re
        #   - First segment (**): (?:[^/]+/)*
        #   - Middle segment (not **): / + seg_re
        #   - Middle segment (**): /(?:[^/]+/)*   [the leading / connects to previous, trailing / connects to next]
        #     But then next segment (not **) should NOT add another /.
        #   - Last segment (not **): / + seg_re  (unless previous was **, in which case no /)
        #   - Last segment (**): /.+
        #
        # Let me track whether the previous segment was ** (which ends with /).

        regex_str = ''
        prev_was_double_star = False

        for i, seg in enumerate(segments):
            is_last = (i == len(segments) - 1)

            if seg == '**':
                if len(segments) == 1:
                    # ** alone
                    regex_str += '.*'
                elif i == 0:
                    # Leading **
                    regex_str += '(?:[^/]+/)*'
                    prev_was_double_star = True
                elif is_last:
                    # Trailing **
                    if prev_was_double_star:
                        # Shouldn't happen (two ** in a row), but handle: just .+
                        regex_str += '.+'
                    else:
                        regex_str += '/.+'
                    prev_was_double_star = False
                else:
                    # Middle **
                    if prev_was_double_star:
                        # Previous was also **, just add another (?:[^/]+/)*
                        regex_str += '(?:[^/]+/)*'
                    else:
                        regex_str += '/(?:[^/]+/)*'
                    prev_was_double_star = True
            else:
                seg_re = _compile_segment(seg)
                if i == 0:
                    regex_str += seg_re
                    prev_was_double_star = False
                else:
                    if prev_was_double_star:
                        # Previous ** already ended with /
                        regex_str += seg_re
                    else:
                        regex_str += '/' + seg_re
                    prev_was_double_star = False

        return bool(re.fullmatch(regex_str, path))


def match(pattern, path):
    """
    Check if a path matches a gitignore-like pattern.
    Returns True if the path matches.
    """
    if not pattern:
        return False

    # Handle trailing slash: pattern matches any proper ancestor directory
    if pattern.endswith('/'):
        pat_no_slash = pattern[:-1]
        # Get all proper ancestor directories
        parts = path.split('/')
        for i in range(1, len(parts)):
            ancestor = '/'.join(parts[:i])
            if _match_core(pat_no_slash, ancestor):
                return True
        return False

    return _match_core(pattern, path)


def filter(paths, patterns):
    """
    Filter paths based on gitignore-like patterns.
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
            if match(pat, p):
                ignored = not neg
        if not ignored:
            out.append(p)
    return out
```