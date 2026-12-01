```python
"""Walk nested dict/list documents."""

__all__ = ["flatten", "depth", "count_leaves", "find_paths", "unflatten_keys"]


def _join(prefix, key):
    return f"{prefix}.{key}" if prefix else str(key)


def flatten(doc, prefix=""):
    """Map dotted path -> leaf value. Lists use their index; empty containers are leaves."""
    if isinstance(doc, dict) and doc:
        out = {}
        for k, v in doc.items():
            out.update(flatten(v, _join(prefix, k)))
        return out
    if isinstance(doc, list) and doc:
        out = {}
        for i, v in enumerate(doc):
            out.update(flatten(v, _join(prefix, i)))
        return out
    return {prefix: doc}


def depth(doc):
    """Nesting depth: scalars and empty containers are 0, [1] is 1, [[1]] is 2."""
    if isinstance(doc, dict) and doc:
        return 1 + max(depth(v) for v in doc.values())
    if isinstance(doc, list) and doc:
        return 1 + max(depth(v) for v in doc)
    return 0


def count_leaves(doc):
    if isinstance(doc, dict) and doc:
        return sum(count_leaves(v) for v in doc.values())
    if isinstance(doc, list) and doc:
        return sum(count_leaves(v) for v in doc)
    return 1


def find_paths(doc, pred, prefix=""):
    """Pre-order list of paths of ALL nodes (containers and leaves) whose value satisfies pred."""
    out = []
    if pred(doc):
        out.append(prefix)
    if isinstance(doc, dict):
        for k, v in doc.items():
            out.extend(find_paths(v, pred, _join(prefix, k)))
    elif isinstance(doc, list):
        for i, v in enumerate(doc):
            out.extend(find_paths(v, pred, _join(prefix, i)))
    return out


def unflatten_keys(doc):
    """Return the set of top-level-to-leaf key paths as tuples (lists contribute ints)."""
    res = set()

    def rec(d, path):
        if isinstance(d, dict) and d:
            for k, v in d.items():
                rec(v, path + (k,))
        elif isinstance(d, list) and d:
            for i, v in enumerate(d):
                rec(v, path + (i,))
        else:
            res.add(path)
    rec(doc, ())
    return res
```
