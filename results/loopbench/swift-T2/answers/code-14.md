

```python
"""Parse a line-oriented event log.

Format:  <ISO time> <LEVEL> <source>: <message>
Lines starting with whitespace continue the previous event's message (joined with "\n").
Blank lines are ignored. Lines starting with '#' are comments.
"""
import re
from dataclasses import dataclass

__all__ = ["Event", "iter_events", "parse_events"]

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

    Args:
        lines: Any iterable of line strings (including infinite generators).
        errors: Optional list that receives (lineno, line) tuples for malformed lines.

    Yields:
        Event objects in the order they appear in the input.
    """
    pending = None
    for lineno, line in enumerate(lines, 1):
        if not line.strip() or line.startswith("#"):
            continue
        if line[0] in " \t":
            if pending is None:
                if errors is not None:
                    errors.append((lineno, line))
                continue
            pending.message += "\n" + line.strip()
            continue
        m = _LINE.match(line)
        if not m:
            if errors is not None:
                errors.append((lineno, line))
            continue
        if pending is not None:
            yield pending
        pending = Event(m.group(1), m.group(2), m.group(3), m.group(4), lineno)
    if pending is not None:
        yield pending


def parse_events(text, on_event, on_error=None):
    """Call on_event(Event) for each event; on_error(lineno, line) for malformed lines. Returns event count."""
    errors = []
    count = 0
    for event in iter_events(text.splitlines(), errors=errors):
        on_event(event)
        count += 1
    if on_error is not None:
        for lineno, line in errors:
            on_error(lineno, line)
    return count
```