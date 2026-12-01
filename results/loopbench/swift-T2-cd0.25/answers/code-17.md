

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
        # A word longer than width is put on its own line unchanged (no padding, no splitting).
        if len(ws) == 1 and len(ws[0]) > width:
            out.append(ws[0])
            continue

        if i == len(lines) - 1 or len(ws) == 1:
            # Last line and single-word lines are left-aligned with single spaces
            # and padded with trailing spaces to width.
            line = " ".join(ws)
            if len(line) < width:
                line += " " * (width - len(line))
            out.append(line)
            continue

        gaps = len(ws) - 1
        spaces = width - sum(len(w) for w in ws)
        each, extra = divmod(spaces, gaps)
        line = ""
        for j, w in enumerate(ws[:-1]):
            # Left-most gaps get one extra space first when they cannot be evenly distributed.
            line += w + " " * (each + (1 if j < extra else 0))
        out.append(line + ws[-1])

    return out
```