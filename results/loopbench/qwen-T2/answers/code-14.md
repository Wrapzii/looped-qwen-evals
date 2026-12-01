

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

    If *errors* is a list, (lineno, line) tuples are appended to it
    whenever a malformed line is encountered.
    """
    pending = None
    lineno = 0
    for line in lines:
        lineno += 1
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
            pending = None
        pending = Event(m.group(1), m.group(2), m.group(3), m.group(4), lineno)
    if pending is not None:
        yield pending


def parse_events(text, on_event, on_error=None):
    """Call on_event(Event) for each event; on_error(lineno, line) for malformed lines. Returns event count."""
    errors = []
    count = 0
    gen = iter_events(text.splitlines(), errors=errors)
    prev_len = 0
    while True:
        prev_len = len(errors)
        try:
            event = next(gen)
        except StopIteration:
            break
        if on_error:
            for i in range(prev_len, len(errors)):
                on_error(*errors[i])
        on_event(event)
        count += 1
    if on_error:
        for i in range(prev_len, len(errors)):
            on_error(*errors[i])
    return count
```