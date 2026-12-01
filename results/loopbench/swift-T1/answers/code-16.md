

```python
"""Path pattern matching (gitignore-like)."""
import re

__all__ = ["match", "filter"]

_cache = {}


def _normalize_path(path):
    p = path
    while p.startswith("/"):
        p = p[1:]
    while p.endswith("/"):
        p = p[:-1]
    return p


def _segment_regex(segment):
    if segment == "**":
        return ".*"

    out = []
    i = 0
    n = len(segment)

    while i < n:
        c = segment[i]

        if c == "*":
            out.append("[^/]*")
            i += 1
        elif c == "?":
            out.append("[^/]")
            i += 1
        elif c == "[":
            j = i + 1
            negate = False

            if j < n and segment[j] == "!":
                negate = True
                j += 1
            if j < n and segment[j] == "^":
                negate = True
                j += 1

            k = j
            if k < n and segment[k] == "]":
                k += 1

            while k < n and segment[k] != "]":
                k += 1

            if k >= n:
                out.append(re.escape("["))
                i += 1
            else:
                body = segment[j:k]
                if negate:
                    body = "^" + body

                if not body:
                    out.append("[^/]")
                else:
                    out.append("[" + body + "]")

                i = k + 1
        else:
            out.append(re.escape(c))
            i += 1

    return "".join(out)


def _anchored_regex(core):
    segments = [s for s in core.split("/") if s != ""]

    if not segments:
        return re.compile(r"\A(?:[^/]+/)*[^/]*\Z")

    blocks = []
    current = []
    leading_star = segments[0] == "**"
    trailing_star = segments[-1] == "**"

    for seg in segments:
        if seg == "**":
            if current:
                blocks.append(current)
                current = []
        else:
            current.append(seg)

    if current:
        blocks.append(current)

    if not blocks:
        return re.compile(r"\A(?:[^/]+/)*[^/]*\Z")

    parts = []

    if leading_star:
        parts.append(r"(?:[^/]+/)*")
    else:
        parts.append(r"\A")

    for idx, block in enumerate(blocks):
        block_re = "/".join(_segment_regex(s) for s in block)

        if idx == 0:
            parts.append(block_re)
        else:
            parts.append(r"(?:/[^/]+)*")
            parts.append("/" + block_re)

    if trailing_star:
        parts.append(r"(?:/[^/]+)+")
    else:
        parts.append(r"\Z")

    return re.compile("".join(parts))


def _compile(pattern):
    compiled = _cache.get(pattern)
    if compiled is not None:
        return compiled

    trailing = pattern.endswith("/")
    core = pattern[:-1] if trailing else pattern

    anchored = "/" in core
    while core.startswith("/"):
        core = core[1:]

    if anchored:
        rx = _anchored_regex(core)

        def matcher(target, rx=rx):
            return rx.match(target) is not None
    else:
        rx = re.compile(_segment_regex(core) + r"\Z")

        def matcher(target, rx=rx):
            last = target.rsplit("/", 1)[-1]
            return rx.match(last) is not None

    compiled = (anchored, trailing, matcher)
    _cache[pattern] = compiled
    return compiled


def match(pattern, path):
    if not pattern:
        return False
    if path is None:
        return False

    anchored, trailing, matcher = _compile(pattern)
    p = _normalize_path(path)

    if not trailing and matcher(p):
        return True

    segments = [s for s in p.split("/") if s != ""]
    for i in range(1, len(segments)):
        if matcher("/".join(segments[:i])):
            return True

    return False


def filter(paths, patterns):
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