

```python
"""Minimal CSV parsing."""

__all__ = ["CSVError", "split_line", "read_records"]


class CSVError(ValueError):
    def __init__(self, msg, col=None):
        super().__init__(msg)
        self.col = col


def _split_line(line, delim):
    fields = []
    i = 0
    n = len(line)

    while True:
        field_start = i
        j = i

        # Whitespace is only ignored when it is around a quoted field.
        # If the delimiter itself is whitespace, it is still a delimiter.
        while j < n and line[j].isspace() and line[j] != delim:
            j += 1

        if j < n and line[j] == '"':
            open_col = j
            j += 1
            buf = []

            while True:
                if j >= n:
                    raise CSVError("unterminated quote", col=open_col)

                ch = line[j]
                if ch == '"':
                    if j + 1 < n and line[j + 1] == '"':
                        buf.append('"')
                        j += 2
                    else:
                        j += 1
                        break
                else:
                    buf.append(ch)
                    j += 1

            while j < n and line[j].isspace() and line[j] != delim:
                j += 1

            if j >= n:
                fields.append("".join(buf))
                break

            if line[j] == delim:
                fields.append("".join(buf))
                i = j + 1
                continue

            raise CSVError("unexpected character after quoted field", col=j)

        else:
            while j < n and line[j] != delim:
                j += 1

            fields.append(line[i:j])

            if j >= n:
                break

            i = j + 1
            continue

    return fields


def split_line(line, delim=","):
    return _split_line(line, delim)


def _unique_header(header):
    reserved = set(header)
    used = set()
    seen = {}
    unique = []

    for name in header:
        seen[name] = seen.get(name, 0) + 1

        if seen[name] == 1:
            unique.append(name)
            used.add(name)
        else:
            n = 2
            while True:
                candidate = f"{name}_{n}"
                if candidate not in reserved and candidate not in used:
                    break
                n += 1

            unique.append(candidate)
            used.add(candidate)

    return unique


def read_records(lines, delim=","):
    it = iter(lines)

    try:
        header_line = next(it).rstrip("\r\n")
    except StopIteration:
        return []

    header = _split_line(header_line, delim)
    unique_header = _unique_header(header)

    out = []
    for line in it:
        line = line.rstrip("\r\n")
        if not line:
            continue

        row = _split_line(line, delim)

        if len(row) < len(unique_header):
            row = row + [None] * (len(unique_header) - len(row))
        elif len(row) > len(unique_header):
            raise CSVError("row has more fields than header")

        out.append(dict(zip(unique_header, row)))

    return out
```