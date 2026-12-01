

```python
"""Parse a line-oriented event log.

Format:  <ISO time> <LEVEL> <source>: <message>
Lines starting with whitespace continue the previous event's message (joined with "\n").
Blank lines are ignored. Lines starting with '#' are comments.
"""
import re
from dataclasses import dataclass

__all__ = ["Event", "parse_events", "iter_events"]

_LINE = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)\s+(DEBUG|INFO|WARN|ERROR)\s+([\w.-]+):\s?(.*)$")


@dataclass
class Event:
    time: str
    level: str
    source: str
    message: str
    lineno: int


def iter_events(lines, errors=None):
    """Lazily yield Event objects from an iterable of lines.

    If ``errors`` is a list, malformed lines are appended to it as
    ``(lineno, line)`` tuples as they are encountered.
    """
    if isinstance(lines, str):
        lines = lines.splitlines()

    pending = None
    for lineno, line in enumerate(lines, 1):
        if not line.strip() or line.startswith("#"):
            continue

        if line[0] in " \t":
            if pending is None:
                if errors is not None:
                    errors.append((lineno, line))
            else:
                pending.message += "\n" + line.strip()
            continue

        m = _LINE.match(line)
        if not m:
            if errors is not None:
                errors.append((lineno, line))
            continue

        if pending is not None:
            yield pending
            pending = None

        pending = Event(m.group(1), m.group(2), m.group(3), m.group(4), lineno)

    if pending is not None:
        yield pending


class _ErrorList(list):
    """List that forwards appended (lineno, line) tuples to a callback."""

    def __init__(self, on_error):
        super().__init__()
        self._on_error = on_error

    def append(self, item):
        super().append(item)
        if self._on_error is not None:
            self._on_error(*item)


def parse_events(text, on_event, on_error=None):
    """Call on_event(Event) for each event; on_error(lineno, line) for malformed lines. Returns event count."""
    errors = _ErrorList(on_error) if on_error is not None else None
    count = 0
    for event in iter_events(text.splitlines(), errors=errors):
        on_event(event)
        count += 1
    return count
```