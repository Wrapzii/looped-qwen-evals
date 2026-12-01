<think>Working... {"decoy": 1}</think>
Here is the file:

```python
"""Walk nested dict/list documents (iterative)."""

__all__ = ["flatten", "depth", "count_leaves", "find_paths", "unflatten_keys"]


def _join(prefix, key):
    return f"{prefix}.{key}" if prefix else str(key)


def _children(doc):
    if isinstance(doc, dict):
        return list(doc.items())
    if isinstance(doc, list):
        return list(enumerate(doc))
    return None


def flatten(doc, prefix=""):
    out = {}
    stack = [(doc, prefix)]
    while stack:
        d, p = stack.pop()
        ch = _children(d)
        if ch:
            for k, v in reversed(ch):
                stack.append((v, _join(p, k)))
        else:
            out[p] = d
    return out


def depth(doc):
    best = 0
    stack = [(doc, 0)]
    while stack:
        d, lvl = stack.pop()
        ch = _children(d)
        if ch:
            for _, v in ch:
                stack.append((v, lvl + 1))
        else:
            best = max(best, lvl)
    return best


def count_leaves(doc):
    n = 0
    stack = [doc]
    while stack:
        d = stack.pop()
        ch = _children(d)
        if ch:
            stack.extend(v for _, v in ch)
        else:
            n += 1
    return n


def find_paths(doc, pred, prefix=""):
    out = []
    stack = [(doc, prefix)]
    while stack:
        d, p = stack.pop()
        if pred(d):
            out.append(p)
        ch = _children(d)
        if ch:
            for k, v in reversed(ch):
                stack.append((v, _join(p, k)))
    return out


def unflatten_keys(doc):
    res = set()
    stack = [(doc, ())]
    while stack:
        d, path = stack.pop()
        ch = _children(d)
        if ch:
            for k, v in ch:
                stack.append((v, path + (k,)))
        else:
            res.add(path)
    return res
```
