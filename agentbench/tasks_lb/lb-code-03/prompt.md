You maintain the Python module `calc.py` shown below.

## Change request

Extend the evaluator:

1. `**` power operator: right-associative and binding tighter than unary minus on its left, so `-2**2 == -4`,
   `2**3**2 == 512`, and `2**-1 == 0.5` (a unary minus is allowed in the exponent).
2. `%` modulo with the same precedence as `*` and `/` (Python semantics).
3. Comparison operators `<`, `<=`, `>`, `>=`, `==`, `!=` with the lowest precedence, non-associative
   (`1 < 2 < 3` is a CalcError). They evaluate to 1 or 0 (ints).
4. Every CalcError raised for a syntax problem must have a `.pos` attribute: the 0-based character index of the
   offending token in the input (for an unexpected end of input, `len(text)`).

Everything that works today must keep working.

## Current `calc.py`

```python
"""Small arithmetic expression evaluator (recursive descent)."""
import math
import re

__all__ = ["CalcError", "evaluate"]

_TOKEN = re.compile(r"\s*(?:(\d+\.\d*|\.\d+|\d+)|([A-Za-z_]\w*)|(.))")
FUNCS = {"min": min, "max": max, "abs": abs, "sqrt": math.sqrt}


class CalcError(Exception):
    pass


def _tokenize(text):
    toks = []
    for m in _TOKEN.finditer(text):
        num, name, op = m.groups()
        if num is not None:
            toks.append(("num", float(num) if "." in num else int(num)))
        elif name is not None:
            toks.append(("name", name))
        elif op is not None and not op.isspace():
            if op not in "+-*/(),":
                raise CalcError(f"bad character {op!r}")
            toks.append(("op", op))
    toks.append(("end", None))
    return toks


class _Parser:
    def __init__(self, text, env):
        self.toks = _tokenize(text)
        self.i = 0
        self.env = env

    def peek(self):
        return self.toks[self.i]

    def take(self, kind=None, value=None):
        tok = self.toks[self.i]
        if (kind and tok[0] != kind) or (value and tok[1] != value):
            raise CalcError(f"expected {value or kind}, got {tok[1]!r}")
        self.i += 1
        return tok

    def expr(self):
        v = self.term()
        while self.peek() in (("op", "+"), ("op", "-")):
            op = self.take()[1]
            r = self.term()
            v = v + r if op == "+" else v - r
        return v

    def term(self):
        v = self.unary()
        while self.peek() in (("op", "*"), ("op", "/")):
            op = self.take()[1]
            r = self.unary()
            if op == "*":
                v = v * r
            else:
                if r == 0:
                    raise CalcError("division by zero")
                v = v / r
        return v

    def unary(self):
        if self.peek() == ("op", "-"):
            self.take()
            return -self.unary()
        if self.peek() == ("op", "+"):
            self.take()
            return self.unary()
        return self.atom()

    def atom(self):
        kind, val = self.peek()
        if kind == "num":
            self.take()
            return val
        if kind == "name":
            self.take()
            if self.peek() == ("op", "("):
                self.take()
                args = [self.expr()]
                while self.peek() == ("op", ","):
                    self.take()
                    args.append(self.expr())
                self.take("op", ")")
                if val not in FUNCS:
                    raise CalcError(f"unknown function {val}")
                return FUNCS[val](*args)
            if val not in self.env:
                raise CalcError(f"unknown variable {val}")
            return self.env[val]
        if (kind, val) == ("op", "("):
            self.take()
            v = self.expr()
            self.take("op", ")")
            return v
        raise CalcError(f"unexpected {val!r}")


def evaluate(text, env=None):
    p = _Parser(text, env or {})
    v = p.expr()
    if p.peek()[0] != "end":
        raise CalcError(f"trailing input {p.peek()[1]!r}")
    return v
```

## What to return

Return the COMPLETE updated `calc.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import calc`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.