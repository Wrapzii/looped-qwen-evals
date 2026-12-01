<think>Working... {"decoy": 1}</think>
Here is the file:

```python
"""Minimal CSV parsing."""

__all__ = ["CSVError", "split_line", "read_records"]


class CSVError(ValueError):
    def __init__(self, msg, col=None):
        super().__init__(msg)
        self.col = col


def split_line(line, delim=","):
    fields = []
    i, n = 0, len(line)
    while True:
        # start of field
        j = i
        while j < n and line[j] in " \t" and line[j] != delim:
            j += 1
        if j < n and line[j] == '"':
            start = j
            j += 1
            buf = []
            while True:
                if j >= n:
                    raise CSVError("unterminated quote", start)
                if line[j] == '"':
                    if j + 1 < n and line[j + 1] == '"':
                        buf.append('"')
                        j += 2
                        continue
                    j += 1
                    break
                buf.append(line[j])
                j += 1
            while j < n and line[j] in " \t" and line[j] != delim:
                j += 1
            if j < n and line[j] != delim:
                raise CSVError("text after closing quote", j)
            fields.append("".join(buf))
        else:
            k = line.find(delim, i)
            if k < 0:
                k = n
            fields.append(line[i:k])
            j = k
        if j >= n:
            return fields
        i = j + 1


def read_records(lines, delim=","):
    it = iter(lines)
    try:
        raw = split_line(next(it).rstrip("\r\n"), delim)
    except StopIteration:
        return []
    seen, header = {}, []
    for h in raw:
        seen[h] = seen.get(h, 0) + 1
        header.append(h if seen[h] == 1 else f"{h}_{seen[h]}")
    out = []
    for line in it:
        line = line.rstrip("\r\n")
        if not line:
            continue
        row = split_line(line, delim)
        if len(row) > len(header):
            raise CSVError("too many fields")
        row = row + [None] * (len(header) - len(row))
        out.append(dict(zip(header, row)))
    return out
```
