"""Reference implementation of SPEC.md for confy. Run: python3 apply.py WORKDIR"""
import sys
from pathlib import Path

SRC = '''"""confy: a small config file format. The specification is SPEC.md."""
import os


class ConfigError(Exception):
    pass


def _read(path, sections, stack):
    real = os.path.realpath(path)
    if real in stack:
        raise ConfigError(f"include cycle: {path}")
    if not os.path.isfile(path):
        raise ConfigError(f"missing file: {path}")
    stack.append(real)
    current = None
    with open(path) as f:
        for n, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line[0] in "#;":
                continue
            if line.startswith("@include"):
                rest = line[len("@include"):]
                if rest[:1] in (" ", "\\t") and rest.strip():
                    inc = rest.strip()
                    if not os.path.isabs(inc):
                        inc = os.path.join(os.path.dirname(path), inc)
                    _read(inc, sections, stack)
                    continue
                raise ConfigError(f"syntax error at {path}:{n}")
            if line.startswith("[") and line.endswith("]"):
                current = line[1:-1].strip()
                sections.setdefault(current, {})
                continue
            if "=" in line:
                if current is None:
                    raise ConfigError(f"key outside any section at {path}:{n}")
                k, v = line.split("=", 1)
                sections[current][k.strip()] = v.strip()
                continue
            raise ConfigError(f"syntax error at {path}:{n}")
    stack.pop()


def _resolve(sections):
    cache, active = {}, set()

    def val(sec, key):
        if (sec, key) in cache:
            return cache[(sec, key)]
        if sec not in sections or key not in sections[sec]:
            raise ConfigError(f"undefined reference {sec}:{key}")
        if (sec, key) in active:
            raise ConfigError(f"reference cycle at {sec}:{key}")
        active.add((sec, key))
        out = expand(sections[sec][key], sec)
        active.discard((sec, key))
        cache[(sec, key)] = out
        return out

    def expand(s, sec):
        out, i = [], 0
        while i < len(s):
            if s[i] == "$" and s[i + 1:i + 2] == "$":
                out.append("$")
                i += 2
            elif s[i] == "$" and s[i + 1:i + 2] == "{":
                j = s.find("}", i + 2)
                if j < 0:
                    out.append(s[i:])
                    break
                ref = s[i + 2:j]
                rs, rk = ref.split(":", 1) if ":" in ref else (sec, ref)
                out.append(val(rs, rk))
                i = j + 1
            else:
                out.append(s[i])
                i += 1
        return "".join(out)

    return {s: {k: val(s, k) for k in kv} for s, kv in sections.items()}


def load(path):
    sections = {}
    _read(path, sections, [])
    return _resolve(sections)
'''
(Path(sys.argv[1]) / "confy" / "__init__.py").write_text(SRC)
