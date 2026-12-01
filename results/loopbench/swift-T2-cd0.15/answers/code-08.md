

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
        # Skip leading whitespace for this field
        while i < n and line[i] in ' \t':
            i += 1

        if i < n and line[i] == '"':
            # Quoted field
            quote_start = i
            i += 1
            cur = ""
            closed = False
            while i < n:
                if line[i] == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        cur += '"'
                        i += 2
                    else:
                        closed = True
                        i += 1
                        break
                else:
                    cur += line[i]
                    i += 1
            if not closed:
                raise CSVError("unterminated quote", col=quote_start)
            # After closing quote, skip whitespace
            while i < n and line[i] in ' \t':
                i += 1
            if i < n and line[i] != delim:
                raise CSVError("junk after closing quote", col=i)
            fields.append(cur)
            if i < n and line[i] == delim:
                i += 1
            else:
                break
        else:
            # Unquoted field
            cur = ""
            while i < n and line[i] != delim:
                cur += line[i]
                i += 1
            fields.append(cur)
            if i < n and line[i] == delim:
                i += 1
            else:
                break
    return fields


def read_records(lines, delim=","):
    it = iter(lines)
    try:
        header = split_line(next(it).rstrip("\r\n"), delim)
    except StopIteration:
        return []
    # Deduplicate header names
    seen = {}
    unique_header = []
    for h in header:
        if h in seen:
            seen[h] += 1
            unique_header.append(f"{h}_{seen[h]}")
        else:
            seen[h] = 1
            unique_header.append(h)
    out = []
    for line in it:
        line = line.rstrip("\r\n")
        if not line:
            continue
        row = split_line(line, delim)
        if len(row) > len(unique_header):
            raise CSVError(
                f"row has {len(row)} fields, expected {len(unique_header)}"
            )
        while len(row) < len(unique_header):
            row.append(None)
        out.append(dict(zip(unique_header, row)))
    return out
```