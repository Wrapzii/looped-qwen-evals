

```python
"""Minimal CSV parsing."""

__all__ = ["CSVError", "split_line", "read_records"]


class CSVError(ValueError):
    def __init__(self, msg, col=None):
        super().__init__(msg)
        self.col = col


def split_line(line, delim=","):
    fields = []
    n = len(line)
    i = 0
    delim_len = len(delim)
    has_delim = delim_len > 0

    while True:
        # A field is quoted if, after any whitespace that is not the start of
        # the delimiter, it begins with a double quote.
        k = i
        while k < n and line[k].isspace() and (not has_delim or not line.startswith(delim, k)):
            k += 1

        if k < n and line[k] == '"':
            start_quote = k
            value = []
            i = k + 1

            while i < n:
                ch = line[i]
                if ch == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        value.append('"')
                        i += 2
                    else:
                        i += 1
                        break
                else:
                    value.append(ch)
                    i += 1
            else:
                raise CSVError("unterminated quote", col=start_quote)

            # Ignore whitespace after the closing quote, unless it is the
            # delimiter itself.
            while i < n and line[i].isspace() and (not has_delim or not line.startswith(delim, i)):
                i += 1

            fields.append(''.join(value))

            if i == n:
                return fields

            if has_delim:
                if not line.startswith(delim, i):
                    raise CSVError("junk after closing quote", col=i)
                i += delim_len
            else:
                raise CSVError("junk after closing quote", col=i)
        else:
            # Unquoted field: preserve all characters, including whitespace.
            if has_delim:
                j = line.find(delim, i)
            else:
                j = n

            if j == -1:
                fields.append(line[i:n])
                return fields

            fields.append(line[i:j])

            if has_delim:
                i = j + delim_len
            else:
                return fields


def read_records(lines, delim=","):
    it = iter(lines)
    try:
        header_line = next(it).rstrip("\r\n")
    except StopIteration:
        return []

    header = split_line(header_line, delim)

    unique_header = []
    used = set()
    for name in header:
        if name not in used:
            unique_header.append(name)
            used.add(name)
        else:
            suffix = 2
            while True:
                candidate = f"{name}_{suffix}"
                if candidate not in used:
                    break
                suffix += 1
            unique_header.append(candidate)
            used.add(candidate)

    out = []
    for line in it:
        line = line.rstrip("\r\n")
        if not line:
            continue

        row = split_line(line, delim)

        if len(row) > len(unique_header):
            raise CSVError("row has more fields than header", col=len(unique_header))

        if len(row) < len(unique_header):
            row.extend([None] * (len(unique_header) - len(row)))

        out.append(dict(zip(unique_header, row)))

    return out
```