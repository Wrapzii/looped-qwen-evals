You maintain the Python module `eventlog.py` shown below.

## Change request

Port this parser to a pull-style API:

- Add `iter_events(lines)` that accepts ANY iterable of lines (including an infinite generator) and lazily yields the
  same `Event` objects the callback version reports, in the same order. It must not read more input than needed to
  produce the next event (a multi-line event is complete when the next non-continuation line or end of input arrives).
- Errors: instead of calling `on_error`, `iter_events` yields nothing for a malformed line and records it; add an
  `errors` keyword argument (a list) that, when given, receives `(lineno, line)` tuples as they are encountered.
- Keep `parse_events(text, on_event, on_error=None)` with identical behaviour, reimplemented on top of `iter_events`.
- `Event` stays a dataclass with the same fields.

## Current `eventlog.py`

```python
"""Parse a line-oriented event log.

Format:  <ISO time> <LEVEL> <source>: <message>
Lines starting with whitespace continue the previous event's message (joined with "\n").
Blank lines are ignored. Lines starting with '#' are comments.
"""
import re
from dataclasses import dataclass

__all__ = ["Event", "parse_events"]

_LINE = re.compile(r"^(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d)\s+(DEBUG|INFO|WARN|ERROR)\s+([\w.-]+):\s?(.*)$")


@dataclass
class Event:
    time: str
    level: str
    source: str
    message: str
    lineno: int


def parse_events(text, on_event, on_error=None):
    """Call on_event(Event) for each event; on_error(lineno, line) for malformed lines. Returns event count."""
    pending = None
    count = 0
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.startswith("#"):
            continue
        if line[0] in " \t":
            if pending is None:
                if on_error:
                    on_error(lineno, line)
                continue
            pending.message += "\n" + line.strip()
            continue
        m = _LINE.match(line)
        if not m:
            if on_error:
                on_error(lineno, line)
            continue
        if pending is not None:
            on_event(pending)
            count += 1
        pending = Event(m.group(1), m.group(2), m.group(3), m.group(4), lineno)
    if pending is not None:
        on_event(pending)
        count += 1
    return count
```

## What to return

Return the COMPLETE updated `eventlog.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import eventlog`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.