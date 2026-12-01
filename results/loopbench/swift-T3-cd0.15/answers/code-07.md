

```python
"""Walk nested dict/list documents."""

__all__ = ["flatten", "depth", "count_leaves", "find_paths", "unflatten_keys"]


def _join(prefix, key):
    return f"{prefix}.{key}" if prefix else str(key)


def flatten(doc, prefix=""):
    """Map dotted path -> leaf value. Lists use their index; empty containers are leaves."""
    out = {}
    stack = [(doc, prefix)]
    while stack:
        node, path = stack.pop()
        if isinstance(node, dict) and node:
            for k, v in node.items():
                stack.append((v, _join(path, k)))
        elif isinstance(node, list) and node:
            for i, v in enumerate(node):
                stack.append((v, _join(path, i)))
        else:
            out[path] = node
    return out


def depth(doc):
    """Nesting depth: scalars and empty containers are 0, [1] is 1, [[1]] is 2."""
    max_depth = 0
    stack = [(doc, 0)]
    while stack:
        node, d = stack.pop()
        if isinstance(node, dict) and node:
            max_depth = max(max_depth, d)
            for v in node.values():
                stack.append((v, d + 1))
        elif isinstance(node, list) and node:
            max_depth = max(max_depth, d)
            for v in node:
                stack.append((v, d + 1))
        else:
            max_depth = max(max_depth, d)
    return max_depth


def count_leaves(doc):
    count = 0
    stack = [doc]
    while stack:
        node = stack.pop()
        if isinstance(node, dict) and node:
            for v in node.values():
                stack.append(v)
        elif isinstance(node, list) and node:
            for v in node:
                stack.append(v)
        else:
            count += 1
    return count


def find_paths(doc, pred, prefix=""):
    """Pre-order list of paths of ALL nodes (containers and leaves) whose value satisfies pred."""
    out = []
    stack = [(doc, prefix)]
    while stack:
        node, path = stack.pop()
        if pred(node):
            out.append(path)
        if isinstance(node, dict):
            for k, v in node.items():
                stack.append((v, _join(path, k)))
        elif isinstance(node, list):
            for i, v in enumerate(node):
                stack.append((v, _join(path, i)))
    return out


def unflatten_keys(doc):
    """Return the set of top-level-to-leaf key paths as tuples (lists contribute ints)."""
    res = set()
    stack = [(doc, ())]
    while stack:
        node, path = stack.pop()
        if isinstance(node, dict) and node:
            for k, v in node.items():
                stack.append((v, path + (k,)))
        elif isinstance(node, list) and node:
            for i, v in enumerate(node):
                stack.append((v, path + (i,)))
        else:
            res.add(path)
    return res
```