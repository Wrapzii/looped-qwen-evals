```python
"""Path pattern matching (simple)."""
import fnmatch

__all__ = ["match", "filter"]


def match(pattern, path):
    return fnmatch.fnmatch(path, pattern)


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
