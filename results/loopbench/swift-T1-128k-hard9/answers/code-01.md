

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
    in_quote = False
    i = 0
    n = len(value)
    while i < n:
        ch = value[i]
        if in_quote:
            if ch == '\\':
                i += 2
                continue
            if ch == '"':
                in_quote = False
            i += 1
        else:
            if ch == '"':
                in_quote = True
                i += 1
            elif ch in ";#" and (i == 0 or value[i - 1].isspace()):
                return value[:i].rstrip()
            else:
                i += 1
    return value.rstrip()


def _ends_in_quote(value):
    in_quote = False
    i = 0
    n = len(value)
    while i < n:
        ch = value[i]
        if in_quote:
            if ch == '\\':
                i += 2
                continue
            if ch == '"':
                in_quote = False
            i += 1
        else:
            if ch == '"':
                in_quote = True
            i += 1
    return in_quote


def _unquote(value):
    if len(value) >= 2 and value[0] == '"' and value[-1] == '"':
        out = []
        i = 1
        n = len(value)
        while i < n - 1:
            ch = value[i]
            if ch == '\\' and i + 1 < n - 1 and value[i + 1] == '"':
                out.append('"')
                i += 2
            else:
                out.append(ch)
                i += 1
        return ''.join(out)
    return value


def _assemble_value(lines):
    parts = []
    pending = None

    for line in lines:
        if pending is not None:
            pending.append(line)
            raw = "\n".join(pending)
            if not _ends_in_quote(raw):
                result = _unquote(_strip_comment(raw))
                if result:
                    parts.append(result)
                pending = None
        else:
            value = _strip_comment(line)
            if value.startswith('"') and _ends_in_quote(value):
                pending = [value]
            else:
                result = _unquote(value)
                if result:
                    parts.append(result)

    if pending is not None:
        raw = "\n".join(pending)
        result = _unquote(_strip_comment(raw))
        if result:
            parts.append(result)

    return "\n".join(parts)


def parse(text):
    """Parse text into {section: {key: value}}. Keys before any section go in "DEFAULT"."""
    data = {"DEFAULT": {}}
    section = "DEFAULT"
    pending_lines = None
    pending_section = None
    pending_key = None
    continuation = False
    any_key = False

    def finalize():
        nonlocal pending_lines, pending_section, pending_key, continuation
        if pending_lines is not None:
            data[pending_section][pending_key] = _assemble_value(pending_lines)
            pending_lines = None
            pending_section = None
            pending_key = None
            continuation = False

    for lineno, raw in enumerate(text.splitlines(), 1):
        stripped = raw.strip()

        if raw and raw[0].isspace():
            if not stripped:
                finalize()
                continue
            if not any_key:
                raise ParseError(lineno, "continuation line before any key")
            if continuation:
                pending_lines.append(stripped)
                continue
            finalize()
        else:
            finalize()

        if not stripped:
            continue
        if stripped[0] in ";#":
            continue

        m = _SECTION.match(stripped)
        if m:
            section = m.group(1)
            if section in data and section != "DEFAULT":
                raise ParseError(lineno, f"duplicate section {section!r}")
            data.setdefault(section, {})
            continue

        m = _KV.match(stripped)
        if not m:
            raise ParseError(lineno, f"cannot parse {raw!r}")

        key = m.group(1).lower()
        if key in data[section]:
            raise ParseError(lineno, f"duplicate key {key!r} in [{section}]")

        pending_lines = [m.group(2)]
        pending_section = section
        pending_key = key
        continuation = True
        any_key = True

    finalize()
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