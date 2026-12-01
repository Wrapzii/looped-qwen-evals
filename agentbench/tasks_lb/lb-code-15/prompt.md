You maintain the Python module `topo.py` shown below.

## Change request

Fix `topo` so the hidden tests pass:

- `order(deps)` takes `{node: iterable_of_prerequisites}`. Nodes that appear only as prerequisites are nodes too.
- The order must be deterministic: whenever several nodes are ready, the smallest (by `<`) comes first.
- If there is a cycle, raise `CycleError` whose `.cycle` attribute is a list of nodes `[a, b, ..., a]` such that each
  node is a prerequisite of the next one... precisely: for consecutive elements x, y, `x in deps[y]`. The cycle must
  start (and end) at the smallest node that lies on any cycle, and among cycles through it, report the one found by
  following, at each step, the smallest prerequisite-of edge that stays on a cycle... To keep it simple, the tests only
  check that `.cycle` is a valid closed cycle in that edge direction that starts at the smallest node lying on any
  cycle, and that it contains no repeated node except the first/last.
- `levels(deps)` groups nodes into lists by longest-prerequisite-chain depth (0 = no prerequisites), each list sorted.
- Self-dependency `{a: [a]}` is a cycle `[a, a]`.

## Current `topo.py`

```python
"""Dependency ordering."""

__all__ = ["CycleError", "order", "levels"]


class CycleError(ValueError):
    def __init__(self, cycle):
        super().__init__("cycle: " + " -> ".join(map(str, cycle)))
        self.cycle = cycle


def order(deps):
    indeg = {n: len(set(p)) for n, p in deps.items()}
    users = {}
    for n, ps in deps.items():
        for p in set(ps):
            users.setdefault(p, []).append(n)
    ready = [n for n, d in indeg.items() if d == 0]
    out = []
    while ready:
        n = ready.pop()
        out.append(n)
        for u in users.get(n, []):
            indeg[u] -= 1
            if indeg[u] == 0:
                ready.append(u)
    if len(out) != len(indeg):
        rest = [n for n in indeg if n not in out]
        raise CycleError(rest)
    return out


def levels(deps):
    lvl = {}
    for n in order(deps):
        lvl[n] = 1 + max((lvl[p] for p in deps.get(n, [])), default=-1)
    out = {}
    for n, l in lvl.items():
        out.setdefault(l, []).append(n)
    return [out[k] for k in sorted(out)]
```

## What to return

Return the COMPLETE updated `topo.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import topo`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.