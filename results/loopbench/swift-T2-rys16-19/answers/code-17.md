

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
        if cur and len(" ".join(cur + [w])) > width:
            lines.append(cur)
            cur = []
        cur.append(w)
    if cur:
        lines.append(cur)

    out = []
    for i, ws in enumerate(lines):
        if i == len(lines) - 1 or len(ws) == 1:
            line = " ".join(ws)
            if len(line) < width:
                line += " " * (width - len(line))
            out.append(line)
        else:
            total = sum(len(w) for w in ws)
            gaps = len(ws) - 1
            spaces = width - total
            each, extra = divmod(spaces, gaps)
            line = ""
            for j, w in enumerate(ws[:-1]):
                line += w + " " * (each + (1 if j < extra else 0))
            line += ws[-1]
            out.append(line)
    return out
```