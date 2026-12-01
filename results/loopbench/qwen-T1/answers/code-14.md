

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


def _remove_line_ending(line):
    if isinstance(line, str):
        if line.endswith("\n"):
            line = line[:-1]
            if line.endswith("\r"):
                line = line[:-1]
        elif line.endswith("\r"):
            line = line[:-1]
    return line


def iter_events(lines, errors=None):
    """Lazily yield Event objects from an iterable of lines.

    If ``errors`` is a list, malformed lines are appended to it as
    ``(lineno, line)`` tuples.  The iterator only advances the input
    when the next event is requested.
    """
    if isinstance(lines, str):
        lines = lines.splitlines()

    pending = None
    lineno = 0

    for line in lines:
        lineno += 1
        line = _remove_line_ending(line)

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


class _ErrorList(list):
    """Internal list that invokes a callback when an error is appended."""

    def __init__(self, on_error):
        self._on_error = on_error

    def append(self, item):
        lineno, line = item
        self._on_error(lineno, line)
        # Intentionally do not retain the item; parse_events only needs
        # the callback to be invoked at the point the error is seen.


def parse_events(text, on_event, on_error=None):
    """Call on_event(Event) for each event; on_error(lineno, line) for malformed lines. Returns event count."""
    count = 0
    if on_error is None:
        events = iter_events(text.splitlines())
    else:
        events = iter_events(text.splitlines(), errors=_ErrorList(on_error))

    for event in events:
        on_event(event)
        count += 1
    return count
```