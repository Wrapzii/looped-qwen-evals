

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
            # No more content; if we've started collecting fields, add the last empty one
            if fields:
                fields.append("")
            else:
                fields.append("")
            break
        if line[i] == '"':
            # Quoted field
            i += 1  # skip opening quote
            cur = ""
            while i < n:
                if line[i] == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        cur += '"'
                        i += 2
                    else:
                        # Closing quote
                        i += 1
                        break
                else:
                    cur += line[i]
                    i += 1
            else:
                # Unterminated quote
                raise CSVError("unterminated quote", col=fields and len(fields) and 0 or 0)
            # After closing quote, skip whitespace
            while i < n and line[i] in ' \t':
                i += 1
            if i < n:
                if line[i] != delim:
                    raise CSVError("unexpected character after closing quote", col=i)
                # It's a delimiter, so we're done with this field
            fields.append(cur)
        else:
            # Unquoted field
            cur = ""
            while i < n and line[i] != delim:
                cur += line[i]
                i += 1
            fields.append(cur)
        if i < n and line[i] == delim:
            i += 1  # skip delimiter, continue to next field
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
        # Pad short rows with None
        while len(row) < len(unique_header):
            row.append(None)
        out.append(dict(zip(unique_header, row)))
    return out
```

Wait, I need to fix the unterminated quote `col` — it should be the index of the opening quote. Let me track that properly.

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
            # No more content; add the last empty field
            if fields:
                fields.append("")
            else:
                fields.append("")
            break
        if line[i] == '"':
            # Quoted field
            open_col = i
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
                raise CSVError("unterminated quote", col=open_col)
            # After closing quote, skip whitespace
            while i < n and line[i] in ' \t':
                i += 1
            if i < n:
                if line[i] != delim:
                    raise CSVError("unexpected character after closing quote", col=i)
                # It's a delimiter, so we're done with this field
            fields.append(cur)
        else:
            # Unquoted field
            cur = ""
            while i < n and line[i] != delim:
                cur += line[i]
                i += 1
            fields.append(cur)
        if i < n and line[i] == delim:
            i += 1  # skip delimiter, continue to next field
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
        # Pad short rows with None
        while len(row) < len(unique_header):
            row.append(None)
        out.append(dict(zip(unique_header, row)))
    return out
```