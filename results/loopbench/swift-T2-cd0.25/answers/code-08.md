

```python
"""Minimal CSV parsing."""

__all__ = ["CSVError", "split_line", "read_records"]


class CSVError(ValueError):
    def __init__(self, msg, col=None):
        super().__init__(msg)
        self.col = col


def split_line(line, delim=","):
    fields = []
    i = 0
    n = len(line)
    while True:
        # Skip leading whitespace in unquoted context
        while i < n and line[i] in " \t":
            i += 1
        if i < n and line[i] == '"':
            # Quoted field
            start = i
            i += 1
            buf = []
            while i < n:
                ch = line[i]
                if ch == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        buf.append('"')
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    buf.append(ch)
                    i += 1
            else:
                raise CSVError("unterminated quote", col=start)
            # After closing quote: only whitespace and/or delimiter allowed
            while i < n and line[i] in " \t":
                i += 1
            if i < n:
                if line[i] == delim:
                    fields.append("".join(buf))
                    i += 1
                else:
                    raise CSVError("unexpected character after closing quote", col=i)
                continue
            fields.append("".join(buf))
            return fields
        # Unquoted field
        start = i
        while i < n and line[i] != delim:
            i += 1
        fields.append(line[start:i])
        if i < n:
            i += 1
            continue
        return fields


def read_records(lines, delim=","):
    it = iter(lines)
    try:
        header = split_line(next(it).rstrip("\r\n"), delim)
    except StopIteration:
        return []
    # Make duplicate header names unique: a, b, a, a -> a, b, a_2, a_3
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
            raise CSVError("row has more fields than header")
        # Pad shorter rows with None
        row = row + [None] * (len(unique_header) - len(row))
        out.append(dict(zip(unique_header, row)))
    return out
```