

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
        while i < n and line[i] in ' \t':
            i += 1

        if i >= n:
            # No more content; if we've started collecting fields, add a trailing empty field
            if fields:
                fields.append("")
            break

        if line[i] == '"':
            # Quoted field
            i += 1  # skip opening quote
            cur = []
            while i < n:
                ch = line[i]
                if ch == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        # Doubled quote -> literal quote
                        cur.append('"')
                        i += 2
                    else:
                        # Closing quote
                        i += 1
                        break
                else:
                    cur.append(ch)
                    i += 1
            else:
                # Unterminated quote
                raise CSVError("unterminated quote", col=fields and len(''.join(fields) + delim) or 0)
            # After closing quote, skip whitespace
            while i < n and line[i] in ' \t':
                i += 1
            if i < n and line[i] != delim:
                # Junk after closing quote
                raise CSVError("unexpected character after closing quote", col=i)
            fields.append(''.join(cur))
        else:
            # Unquoted field
            cur = []
            while i < n and line[i] != delim:
                cur.append(line[i])
                i += 1
            fields.append(''.join(cur))

        # If we hit the delimiter, continue to next field
        if i < n and line[i] == delim:
            i += 1
            continue
        # If we're at the end, we've already handled it above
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
    header = unique_header

    out = []
    for line in it:
        line = line.rstrip("\r\n")
        if not line:
            continue
        row = split_line(line, delim)
        if len(row) > len(header):
            raise CSVError(f"row has {len(row)} fields, expected {len(header)}")
        # Pad row with None if shorter than header
        row = row + [None] * (len(header) - len(row))
        out.append(dict(zip(header, row)))
    return out
```