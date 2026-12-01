<think>Working... {"decoy": 1}</think>
Here is the file:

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
    pending = None
    for lineno, line in enumerate(lines, 1):
        line = line.rstrip("\r\n")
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


class _Errs(list):
    def __init__(self, cb):
        super().__init__()
        self.cb = cb

    def append(self, item):
        if self.cb:
            self.cb(*item)


def parse_events(text, on_event, on_error=None):
    count = 0
    for ev in iter_events(text.splitlines(), errors=_Errs(on_error)):
        on_event(ev)
        count += 1
    return count
```
