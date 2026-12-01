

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
        # Skip leading whitespace
        while i < n and line[i] == ' ':
            i += 1

        if i < n and line[i] == '"':
            # Quoted field
            quote_start = i
            i += 1  # skip opening quote
            cur = ""
            closed = False
            while i < n:
                if line[i] == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        cur += '"'
                        i += 2
                    else:
                        # Closing quote
                        i += 1
                        closed = True
                        break
                else:
                    cur += line[i]
                    i += 1
            if not closed:
                raise CSVError("unterminated quote", col=quote_start)
            # After closing quote, skip whitespace
            while i < n and line[i] == ' ':
                i += 1
            # Next must be delimiter or end of string
            if i < n and line[i] != delim:
                raise CSVError("junk after closing quote", col=i)
            fields.append(cur)
        else:
            # Unquoted field
            cur = ""
            while i < n and line[i] != delim:
                cur += line[i]
                i += 1
            fields.append(cur)

        # Check for delimiter to continue
        if i < n and line[i] == delim:
            i += 1
            continue
        else:
            break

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
            raise CSVError("row has more fields than header")
        if len(row) < len(unique_header):
            row = row + [None] * (len(unique_header) - len(row))
        out.append(dict(zip(unique_header, row)))
    return out
```