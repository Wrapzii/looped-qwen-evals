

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
    i = 0
    n = len(line)
    in_q = False
    quote_start = -1

    while i < n:
        ch = line[i]
        if in_q:
            if ch == '"':
                if i + 1 < n and line[i + 1] == '"':
                    cur += '"'
                    i += 2
                    continue
                else:
                    in_q = False
                    i += 1
                    while i < n and line[i] in ' \t':
                        i += 1
                    if i < n and line[i] != delim:
                        raise CSVError("unexpected character after closing quote", col=i)
                    continue
            else:
                cur += ch
                i += 1
        else:
            if ch == '"':
                in_q = True
                quote_start = i
                if cur.strip() == '':
                    cur = ''
                i += 1
            elif ch == delim:
                fields.append(cur)
                cur = ""
                i += 1
            else:
                cur += ch
                i += 1

    if in_q:
        raise CSVError("unterminated quote", col=quote_start)

    fields.append(cur)
    return fields


def read_records(lines, delim=","):
    it = iter(lines)
    try:
        header = split_line(next(it).rstrip("\r\n"), delim)
    except StopIteration:
        return []

    # Make duplicate header names unique
    seen = {}
    unique_header = []
    for name in header:
        if name in seen:
            seen[name] += 1
            unique_header.append(f"{name}_{seen[name]}")
        else:
            seen[name] = 1
            unique_header.append(name)

    out = []
    for line in it:
        line = line.rstrip("\r\n")
        if not line:
            continue
        row = split_line(line, delim)
        if len(row) > len(unique_header):
            raise CSVError(f"row has {len(row)} fields, expected {len(unique_header)}")
        while len(row) < len(unique_header):
            row.append(None)
        out.append(dict(zip(unique_header, row)))
    return out
```