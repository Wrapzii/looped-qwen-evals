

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
    in_quotes = False
    i = 0
    while i < len(value):
        ch = value[i]
        if ch == '\\' and in_quotes and i + 1 < len(value) and value[i + 1] == '"':
            i += 2
            continue
        if ch == '"':
            in_quotes = not in_quotes
        elif ch in ";#" and not in_quotes and (i == 0 or value[i - 1].isspace()):
            return value[:i].rstrip()
        i += 1
    return value.rstrip()


def _unquote(value):
    if len(value) >= 2 and value[0] == value[-1] == '"':
        return value[1:-1].replace('\\"', '"')
    return value


def parse(text):
    """Parse text into {section: {key: value}}. Keys before any section go in "DEFAULT"."""
    data = {"DEFAULT": {}}
    section = "DEFAULT"
    in_continuation = False
    prev_key = None
    for lineno, raw in enumerate(text.splitlines(), 1):
        # Continuation line: starts with whitespace
        if raw and raw[0].isspace():
            stripped = raw.strip()
            if not stripped:
                in_continuation = False
                continue
            if not in_continuation:
                raise ParseError(lineno, "continuation line before any key")
            stripped = _strip_comment(stripped)
            data[section][prev_key] = data[section][prev_key] + "\n" + stripped
            continue

        line = raw.strip()
        if not line:
            in_continuation = False
            continue
        if line[0] in ";#":
            in_continuation = False
            continue
        m = _SECTION.match(line)
        if m:
            section = m.group(1)
            if section in data and section != "DEFAULT":
                raise ParseError(lineno, f"duplicate section {section!r}")
            data.setdefault(section, {})
            in_continuation = False
            continue
        m = _KV.match(line)
        if not m:
            raise ParseError(lineno, f"cannot parse {raw!r}")
        key, value = m.group(1).lower(), _unquote(_strip_comment(m.group(2)))
        if key in data[section]:
            raise ParseError(lineno, f"duplicate key {key!r} in [{section}]")
        data[section][key] = value
        in_continuation = True
        prev_key = key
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