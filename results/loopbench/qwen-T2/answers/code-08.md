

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
    in_q = False
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if in_q:
            if ch == '"':
                if i + 1 < n and line[i + 1] == '"':
                    cur += '"'
                    i += 2
                    continue
                in_q = False
                i += 1
                # After closing quote, only whitespace and delimiter are allowed
                j = i
                while j < n and line[j].isspace():
                    j += 1
                if j == n:
                    # End of line after closing quote: valid
                    fields.append(cur)
                    cur = ""
                    break
                if line[j] == delim:
                    fields.append(cur)
                    cur = ""
                    i = j + 1
                    continue
                # Junk after closing quote
                raise CSVError("unexpected character after closing quote", col=j)
            else:
                cur += ch
                i += 1
        else:
            if ch == '"':
                # Opening quote: check if it's a quoted field
                # A quoted field starts with " and may be surrounded by whitespace
                # We enter quoted mode
                in_q = True
                i += 1
            elif ch == delim:
                fields.append(cur)
                cur = ""
                i += 1
            else:
                cur += ch
                i += 1
    if in_q:
        # Find the opening quote index
        # We need to track where the opening quote was
        # Re-scan to find it
        # Actually, we should track it during parsing
        # Let's restructure to track the opening quote position
        raise CSVError("unterminated quote", col=_find_opening_quote(line, delim))
    if cur or fields:
        fields.append(cur)
    if not fields:
        fields = [""]
    return fields


def _find_opening_quote(line, delim=","):
    """Find the index of the opening quote that was never terminated."""
    in_q = False
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if in_q:
            if ch == '"':
                if i + 1 < n and line[i + 1] == '"':
                    i += 2
                    continue
                in_q = False
                i += 1
                # After closing quote, skip whitespace
                j = i
                while j < n and line[j].isspace():
                    j += 1
                if j == n:
                    return None  # Actually terminated
                if line[j] == delim:
                    i = j + 1
                    continue
                return None  # Junk, not unterminated
            else:
                i += 1
        else:
            if ch == '"':
                # This is a potential opening quote
                # Check if it's actually an opening quote (not part of unquoted text)
                # In our parser, any " in unquoted mode starts a quoted field
                # So this is the opening quote
                # Now check if it's ever closed
                j = i + 1
                while j < n:
                    if line[j] == '"':
                        if j + 1 < n and line[j + 1] == '"':
                            j += 2
                            continue
                        # Found closing quote
                        return None  # It was terminated
                    j += 1
                # Never closed
                return i
            elif ch == delim:
                i += 1
            else:
                i += 1
    return None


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
            raise CSVError(f"row has {len(row)} fields, expected {len(unique_header)}")
        # Pad short rows with None
        while len(row) < len(unique_header):
            row.append(None)
        out.append(dict(zip(unique_header, row)))
    return out
```

Wait, I need to reconsider the approach. The `_find_opening_quote` function is inefficient and error-prone. Let me restructure `split_line` to track the opening quote position during parsing.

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
    in_q = False
    q_start = -1
    i = 0
    n = len(line)
    while i < n:
        ch = line[i]
        if in_q:
            if ch == '"':
                if i + 1 < n and line[i + 1] == '"':
                    cur += '"'
                    i += 2
                    continue
                in_q = False
                i += 1
                # After closing quote, only whitespace and delimiter are allowed
                j = i
                while j < n and line[j].isspace():
                    j += 1
                if j == n:
                    # End of line after closing quote: valid
                    fields.append(cur)
                    cur = ""
                    break
                if line[j] == delim:
                    fields.append(cur)
                    cur = ""
                    i = j + 1
                    continue
                # Junk after closing quote
                raise CSVError("unexpected character after closing quote", col=j)
            else:
                cur += ch
                i += 1
        else:
            if ch == '"':
                in_q = True
                q_start = i
                i += 1
            elif ch == delim:
                fields.append(cur)
                cur = ""
                i += 1
            else:
                cur += ch
                i += 1
    if in_q:
        raise CSVError("unterminated quote", col=q_start)
    if cur or fields:
        fields.append(cur)
    if not fields:
        fields = [""]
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
            raise CSVError(f"row has {len(row)} fields, expected {len(unique_header)}")
        # Pad short rows with None
        while len(row) < len(unique_header):
            row.append(None)
        out.append(dict(zip(unique_header, row)))
    return out
```