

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
        if len(word) > width:
            if cur:
                lines.append(("normal", cur))
                cur = []
                cur_len = 0
            lines.append(("long", [word]))
            continue

        if not cur:
            cur = [word]
            cur_len = len(word)
        elif cur_len + 1 + len(word) <= width:
            cur.append(word)
            cur_len += 1 + len(word)
        else:
            lines.append(("normal", cur))
            cur = [word]
            cur_len = len(word)

    if cur:
        lines.append(("normal", cur))

    out = []
    last = len(lines) - 1

    for i, (kind, ws) in enumerate(lines):
        if kind == "long":
            out.append(" ".join(ws))
            continue

        if i == last or len(ws) == 1:
            line = " ".join(ws)
            if len(line) < width:
                line += " " * (width - len(line))
            out.append(line)
            continue

        gaps = len(ws) - 1
        spaces = width - sum(len(w) for w in ws)
        each, extra = divmod(spaces, gaps)

        parts = []
        for j, w in enumerate(ws):
            if j == gaps:
                parts.append(w)
            else:
                parts.append(w + " " * (each + (1 if j < extra else 0)))

        out.append("".join(parts))

    return out
```