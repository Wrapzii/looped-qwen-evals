<think>Working... {"decoy": 1}</think>
Here is the file:

```python
"""Path pattern matching (gitignore-like)."""
import re

__all__ = ["match", "filter"]


def _seg_re(seg):
    out, i = "", 0
    while i < len(seg):
        c = seg[i]
        if c == "*":
            out += "[^/]*"
        elif c == "?":
            out += "[^/]"
        elif c == "[":
            j = seg.find("]", i + 2 if i + 1 < len(seg) and seg[i + 1] == "!" else i + 1)
            if j < 0:
                out += re.escape(c)
            else:
                body = seg[i + 1:j]
                neg = body.startswith("!")
                if neg:
                    body = body[1:]
                body = body.replace("\\", "\\\\")
                out += "(?!/)[" + ("^/" if neg else "") + body + "]"
                i = j
        else:
            out += re.escape(c)
        i += 1
    return out


def _compile(pattern):
    p = pattern
    anchored = "/" in p.rstrip("/")
    p = p.strip("/") if anchored else p.rstrip("/")
    segs = p.split("/")
    if not anchored:
        segs = ["**"] + segs
    parts = []
    for k, sg in enumerate(segs):
        last = k == len(segs) - 1
        if sg == "**":
            if k == 0:
                parts.append(".+" if last else "(?:[^/]+/)*")
            else:
                parts.append("/.+" if last else "(?:/[^/]+)*")
        else:
            sep = "" if k == 0 or (k == 1 and segs[0] == "**") else "/"
            parts.append(sep + _seg_re(sg))
    rx = "".join(parts)
    return re.compile("^" + rx + "$")


def match(pattern, path):
    """Does `pattern` match exactly this path (no directory/ancestor semantics)?"""
    return bool(_compile(pattern).match(path.strip("/")))


def _matches(pat, path):
    is_dir = pat.endswith("/")
    parts = path.strip("/").split("/")
    cands = ["/".join(parts[:i]) for i in range(1, len(parts) + (0 if is_dir else 1))]
    rx = _compile(pat)
    return any(rx.match(c) for c in cands)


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
            if _matches(pat, p):
                ignored = not neg
        if not ignored:
            out.append(p)
    return out
```
