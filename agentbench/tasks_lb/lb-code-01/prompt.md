You maintain the Python module `inifile.py` shown below.

## Change request

Users report two bugs:

1. A value such as `motd = "hello ; world"  ; greeting` comes back as `"hello` - inline comments (`;` or `#` preceded by
   whitespace) must only be stripped when they are outside double quotes. Quoted values must be returned without their
   surrounding quotes, with `\"` inside quotes meaning a literal quote.
2. Continuation lines are not supported: a line that starts with whitespace and follows a `key = value` line continues
   that value; it must be appended to the previous value joined by a single newline (after stripping the
   continuation line). Blank lines end a continuation. A continuation line before any key is a ParseError.

Fix both without changing any other behaviour.

## Current `inifile.py`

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


def _strip_comment(value):
    for i, ch in enumerate(value):
        if ch in ";#" and (i == 0 or value[i - 1].isspace()):
            return value[:i].rstrip()
    return value.rstrip()


def _unquote(value):
    if len(value) >= 2 and value[0] == value[-1] == '"':
        return value[1:-1]
    return value


def parse(text):
    """Parse text into {section: {key: value}}. Keys before any section go in "DEFAULT"."""
    data = {"DEFAULT": {}}
    section = "DEFAULT"
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line[0] in ";#":
            continue
        m = _SECTION.match(line)
        if m:
            section = m.group(1)
            if section in data and section != "DEFAULT":
                raise ParseError(lineno, f"duplicate section {section!r}")
            data.setdefault(section, {})
            continue
        m = _KV.match(line)
        if not m:
            raise ParseError(lineno, f"cannot parse {raw!r}")
        key, value = m.group(1).lower(), _unquote(_strip_comment(m.group(2)))
        if key in data[section]:
            raise ParseError(lineno, f"duplicate key {key!r} in [{section}]")
        data[section][key] = value
    return data


class Config:
    TRUE = {"1", "yes", "true", "on"}
    FALSE = {"0", "no", "false", "off"}

    def __init__(self, text):
        self._data = parse(text)

    def sections(self):
        return [s for s in self._data if s != "DEFAULT"]

    def _raw(self, section, key):
        key = key.lower()
        if key in self._data.get(section, {}):
            return self._data[section][key]
        if key in self._data["DEFAULT"]:
            return self._data["DEFAULT"][key]
        raise KeyError(f"{section}.{key}")

    def get(self, section, key, default=None, _depth=0):
        try:
            value = self._raw(section, key)
        except KeyError:
            if default is not None:
                return default
            raise
        if _depth > 10:
            raise ValueError("interpolation too deep")
        return _REF.sub(lambda m: self.get(m.group(1), m.group(2), _depth=_depth + 1), value)

    def getint(self, section, key, default=None):
        v = self.get(section, key, None if default is None else str(default))
        return int(v, 0)

    def getbool(self, section, key, default=None):
        v = self.get(section, key, None if default is None else str(default)).lower()
        if v in self.TRUE:
            return True
        if v in self.FALSE:
            return False
        raise ValueError(f"not a boolean: {v!r}")
```

## What to return

Return the COMPLETE updated `inifile.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import inifile`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.