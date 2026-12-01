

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
            for k in reversed(list(node.keys())):
                stack.append((node[k], _join(path, k)))
        elif isinstance(node, list) and node:
            for i in range(len(node) - 1, -1, -1):
                stack.append((node[i], _join(path, i)))
        else:
            out[path] = node

    return out


def depth(doc):
    """Nesting depth: scalars and empty containers are 0, [1] is 1, [[1]] is 2."""
    max_depth = 0
    stack = [(doc, 0)]

    while stack:
        node, current_depth = stack.pop()

        if current_depth > max_depth:
            max_depth = current_depth

        if isinstance(node, dict) and node:
            for value in node.values():
                stack.append((value, current_depth + 1))
        elif isinstance(node, list) and node:
            for value in node:
                stack.append((value, current_depth + 1))

    return max_depth


def count_leaves(doc):
    count = 0
    stack = [doc]

    while stack:
        node = stack.pop()

        if isinstance(node, dict) and node:
            stack.extend(node.values())
        elif isinstance(node, list) and node:
            stack.extend(node)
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
            for k in reversed(list(node.keys())):
                stack.append((node[k], _join(path, k)))
        elif isinstance(node, list):
            for i in range(len(node) - 1, -1, -1):
                stack.append((node[i], _join(path, i)))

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