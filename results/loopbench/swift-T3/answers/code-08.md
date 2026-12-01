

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
    while i < n:
        # Skip leading whitespace in unquoted fields
        while i < n and line[i] in ' \t':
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
                # Unterminated quote
                raise CSVError("unterminated quote", col=start)
            # After closing quote, skip whitespace
            while i < n and line[i] in ' \t':
                i += 1
            if i < n and line[i] != delim:
                raise CSVError("junk after closing quote", col=i)
            fields.append("".join(buf))
        else:
            # Unquoted field
            buf = []
            while i < n and line[i] != delim:
                buf.append(line[i])
                i += 1
            fields.append("".join(buf))

        if i < n and line[i] == delim:
            i += 1
            # If we're at the end, append an empty field for the trailing delimiter
            if i >= n:
                fields.append("")
                break
    else:
        # If the line was empty, we need at least one empty field
        if n == 0:
            fields.append("")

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
    header = unique_header

    out = []
    for line in it:
        line = line.rstrip("\r\n")
        if not line:
            continue
        row = split_line(line, delim)
        if len(row) > len(header):
            raise CSVError("row has more fields than header")
        # Pad row with None if shorter than header
        while len(row) < len(header):
            row.append(None)
        out.append(dict(zip(header, row)))
    return out
```