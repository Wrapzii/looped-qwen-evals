

```python
"""Walk nested dict/list documents."""

__all__ = ["flatten", "depth", "count_leaves", "find_paths", "unflatten_keys"]


def _join(prefix, key):
    return f"{prefix}.{key}" if prefix else str(key)


def flatten(doc, prefix=""):
    """Map dotted path -> leaf value. Lists use their index; empty containers are leaves."""
    out = {}
    stack = [(prefix, doc)]
    while stack:
        p, v = stack.pop()
        if isinstance(v, dict) and v:
            for k in reversed(list(v.keys())):
                stack.append((_join(p, k), v[k]))
        elif isinstance(v, list) and v:
            for i in range(len(v) - 1, -1, -1):
                stack.append((_join(p, i), v[i]))
        else:
            out[p] = v
    return out


def depth(doc):
    """Nesting depth: scalars and empty containers are 0, [1] is 1, [[1]] is 2."""
    best = 0
    stack = [(doc, 0)]
    while stack:
        v, d = stack.pop()
        if isinstance(v, dict) and v:
            best = max(best, d + 1)
            for child in v.values():
                stack.append((child, d + 1))
        elif isinstance(v, list) and v:
            best = max(best, d + 1)
            for child in v:
                stack.append((child, d + 1))
    return best


def count_leaves(doc):
    total = 0
    stack = [doc]
    while stack:
        v = stack.pop()
        if isinstance(v, dict) and v:
            for child in v.values():
                stack.append(child)
        elif isinstance(v, list) and v:
            for child in v:
                stack.append(child)
        else:
            total += 1
    return total


def find_paths(doc, pred, prefix=""):
    """Pre-order list of paths of ALL nodes (containers and leaves) whose value satisfies pred."""
    out = []
    stack = [(prefix, doc)]
    while stack:
        p, v = stack.pop()
        if pred(v):
            out.append(p)
        if isinstance(v, dict):
            for k in reversed(list(v.keys())):
                stack.append((_join(p, k), v[k]))
        elif isinstance(v, list):
            for i in range(len(v) - 1, -1, -1):
                stack.append((_join(p, i), v[i]))
    return out


def unflatten_keys(doc):
    """Return the set of top-level-to-leaf key paths as tuples (lists contribute ints)."""
    res = set()
    stack = [((), doc)]
    while stack:
        path, v = stack.pop()
        if isinstance(v, dict) and v:
            for k in reversed(list(v.keys())):
                stack.append((path + (k,), v[k]))
        elif isinstance(v, list) and v:
            for i in range(len(v) - 1, -1, -1):
                stack.append((path + (i,), v[i]))
        else:
            res.add(path)
    return res
```