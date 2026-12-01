"""confy: a small config file format. The specification is SPEC.md."""
import os


class ConfigError(Exception):
    pass


def _read(path, sections):
    """Read one file's lines into sections (dict of dicts)."""
    current = None
    with open(path) as f:
        for n, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line[0] in "#;":
                continue
            if line.startswith("[") and line.endswith("]"):
                current = line[1:-1].strip()
                sections.setdefault(current, {})
                continue
            if line.startswith("@include"):
                raise NotImplementedError("includes")
            if "=" in line:
                k, v = line.split("=", 1)
                sections[current][k.strip()] = v.strip()
                continue
            raise ConfigError(f"syntax error at line {n}")


def _resolve(sections):
    """Resolve ${...} references in every value (SPEC.md, Values)."""
    raise NotImplementedError("interpolation")


def load(path):
    sections = {}
    _read(path, sections)
    return _resolve(sections)
