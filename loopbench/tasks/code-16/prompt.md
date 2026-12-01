You maintain the Python module `pathmatch.py` shown below.

## Change request

Rewrite matching to support gitignore-like patterns (do not use `fnmatch`/`glob`):

- Paths and patterns use `/`. `*` matches any run of characters except `/` (including empty); `?` one character
  except `/`; `[abc]`, ranges `[a-z]` and negated `[!abc]` match one non-`/` character.
- `**` as a whole path segment matches zero or more segments: `a/**/b` matches `a/b`, `a/x/b`, `a/x/y/b`; a leading
  `**/x` matches `x` at any depth; a trailing `a/**` matches everything under `a` (but not `a` itself).
- A pattern WITHOUT any `/` (other than a trailing one) matches against the last segment of the path at any depth
  (`*.log` matches `x/y/z.log`). A pattern containing `/` is anchored at the root (a leading `/` is allowed and ignored).
- A trailing `/` means "directory": in `filter`, the pattern matches a path if it matches any proper ancestor directory
  of the path (e.g. `build/` excludes `build/a.o` and `src/build/x`), and does not match the path itself.
- Any pattern also matches all paths under a matching directory (`docs` excludes `docs/a.md`).
- `filter(paths, patterns)` returns the paths NOT ignored, in input order. Patterns are applied in order, last match
  wins; a pattern starting with `!` re-includes. Blank patterns and patterns starting with `#` are skipped.

## Current `pathmatch.py`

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

## What to return

Return the COMPLETE updated `pathmatch.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import pathmatch`; keep the public
names. Do not include tests in the file.
