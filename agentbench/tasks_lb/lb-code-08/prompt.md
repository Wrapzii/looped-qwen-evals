You maintain the Python module `csvlite.py` shown below.

## Change request

Bug reports against `csvlite`:

1. `split_line('a,"b,c",d')` returns 4 fields; quoted fields may contain the delimiter.
2. Doubled quotes inside a quoted field mean one literal quote: `'"say ""hi""",x'` -> `['say "hi"', 'x']`.
3. Trailing empty fields are dropped: `'a,b,'` must give `['a', 'b', '']` and `''` must give `['']`.
4. Whitespace around a quoted field (`'a,  "b" ,c'`) must be ignored (field is `b`); whitespace in unquoted fields is
   kept as-is.
5. An unterminated quote, or text after a closing quote other than whitespace/delimiter, raises `CSVError`
   whose `.col` is the 0-based index (in the line) where the problem was detected: for an unterminated quote that
   is the index of the opening quote; for junk after a closing quote it is the index of the first junk character.
6. `read_records(lines)`: duplicate header names must be made unique by appending `_2`, `_3`, ... in order of
   appearance (`a,b,a,a` -> `a, b, a_2, a_3`), rows shorter than the header are padded with `None`, longer rows raise
   `CSVError`.

The `delim` parameter must keep working for all of this.

## Current `csvlite.py`

```python
"""Minimal CSV parsing."""

__all__ = ["CSVError", "split_line", "read_records"]


class CSVError(ValueError):
    def __init__(self, msg, col=None):
        super().__init__(msg)
        self.col = col


def split_line(line, delim=","):
    fields = []
    cur = ""
    in_q = False
    for ch in line:
        if ch == '"':
            in_q = not in_q
        elif ch == delim:
            fields.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        fields.append(cur)
    if in_q:
        raise CSVError("unterminated quote")
    return fields


def read_records(lines, delim=","):
    it = iter(lines)
    try:
        header = split_line(next(it).rstrip("\r\n"), delim)
    except StopIteration:
        return []
    out = []
    for line in it:
        line = line.rstrip("\r\n")
        if not line:
            continue
        row = split_line(line, delim)
        out.append(dict(zip(header, row)))
    return out
```

## What to return

Return the COMPLETE updated `csvlite.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import csvlite`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.