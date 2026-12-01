

```python
"""Tiny INI-style configuration parser."""
import re

__all__ = ["ParseError", "parse", "Config"]

_SECTION = re.compile(r"^\[([A-Za-z0-9_.-]+)\]$")
_KV = re.compile(r"^([A-Za-z0-9_.-]+)\s*=\s*(.*)$")
_REF = re.compile(r"\$\{([A-Za-z0-9_.-]+):([A-Za-z0-9_.-]+)\}")


class ParseError(ValueError):
    def __init__(self, lineno, msg):
        super().__init__(f"line {lineno}: {msg}")
        self.lineno = lineno


def _strip_comment_line(value, in_quotes=False):
    """Strip an inline comment from one line.

    Returns a tuple ``(value, in_quotes)`` where ``in_quotes`` is the