

```python
"""Full text justification."""

__all__ = ["justify"]


def justify(text, width):
    if width < 1:
        raise ValueError("width must be at least 1")

    words = text.split()
    if not words:
        return []

    lines = []
    cur = []
    cur_len = 0

    for word in words:
        word_len = len(word)

        if word_len > width:
            if cur:
                lines.append(cur)
                cur = []
                cur_len = 0
            lines.append([word])
            continue

        if cur and cur_len + 1 + word_len > width:
            lines.append(cur)
            cur = []
            cur_len = 0

        cur.append(word)
        if len(cur) == 1:
            cur_len = word_len
        else:
            cur_len += 1 + word_len

    if cur:
        lines.append(cur)

    out = []
    last_index = len(lines) - 1

    for i, ws in enumerate(lines):
        if len(ws) == 1:
            word = ws[0]
            if len(word) > width:
                out.append(word)
            else:
                out.append(word.ljust(width))
            continue

        if i == last_index:
            line = " ".join(ws)
            if len(line) <= width:
                out.append(line.ljust(width))
            else:
                out.append(line)
            continue

        total = sum(len(w) for w in ws)
        gaps = len(ws) - 1
        spaces = width - total
        each, extra = divmod(spaces, gaps)

        parts = []
        for j, w in enumerate(ws[:-1]):
            parts.append(w + " " * (each + (1 if j < extra else 0)))
        parts.append(ws[-1])
        out.append("".join(parts))

    return out
```