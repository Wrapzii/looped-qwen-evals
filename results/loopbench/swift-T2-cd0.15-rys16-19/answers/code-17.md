

```python
"""Full text justification."""

__all__ = ["justify"]


def justify(text, width):
    if width < 1:
        raise ValueError("width must be >= 1")

    words = text.split()
    if not words:
        return []

    lines, cur = [], []
    for w in words:
        if cur:
            needed = sum(len(x) for x in cur) + len(cur) + len(w)
            if needed > width:
                lines.append(cur)
                cur = []
        cur.append(w)
    if cur:
        lines.append(cur)

    out = []
    for i, ws in enumerate(lines):
        if len(ws) == 1:
            w = ws[0]
            if len(w) > width:
                out.append(w)
            else:
                out.append(w + " " * (width - len(w)))
            continue

        if i == len(lines) - 1:
            out.append(" ".join(ws).ljust(width))
            continue

        total = sum(len(w) for w in ws)
        spaces = width - total
        gaps = len(ws) - 1
        each, extra = divmod(spaces, gaps)
        parts = []
        for j, w in enumerate(ws):
            parts.append(w)
            if j < gaps:
                parts.append(" " * (each + (1 if j < extra else 0)))
        out.append("".join(parts))

    return out
```