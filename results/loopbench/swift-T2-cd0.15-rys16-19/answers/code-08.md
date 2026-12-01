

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
    state = "NORMAL"  # NORMAL, IN_QUOTE, AFTER_QUOTE
    quote_start = -1
    i = 0
    n = len(line)

    while i < n:
        ch = line[i]
        if state == "NORMAL":
            if ch == '"':
                state = "IN_QUOTE"
                cur = ""
                quote_start = i
            elif ch == delim:
                fields.append(cur)
                cur = ""
            else:
                cur += ch
        elif state == "IN_QUOTE":
            if ch == '"':
                if i + 1 < n and line[i + 1] == '"':
                    cur += '"'
                    i += 1
                else:
                    state = "AFTER_QUOTE"
            else:
                cur += ch
        elif state == "AFTER_QUOTE":
            if ch == delim:
                fields.append(cur)
                cur = ""
                state = "NORMAL"
            elif ch in (" ", "\t"):
                pass
            else:
                raise CSVError(
                    f"unexpected character after closing quote: {ch!r}", col=i
                )
        i += 1

    if state == "IN_QUOTE":
        raise CSVError("unterminated quote", col=quote_start)

    fields.append(cur)
    return fields


def read_records(lines, delim=","):
    it = iter(lines)
    try:
        header = split_line(next(it).rstrip("\r\n"), delim)
    except StopIteration:
        return []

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
            raise CSVError(
                f"row has {len(row)} fields, expected {len(unique_header)}"
            )
        while len(row) < len(unique_header):
            row.append(None)
        out.append(dict(zip(unique_header, row)))
    return out
```