<think>Working... {"decoy": 1}</think>
Here is the file:

```python
"""Small arithmetic expression evaluator (recursive descent)."""
import math
import re

__all__ = ["CalcError", "evaluate"]

_TOKEN = re.compile(r"\s*(?:(\d+\.\d*|\.\d+|\d+)|([A-Za-z_]\w*)|(\*\*|<=|>=|==|!=|.))")
FUNCS = {"min": min, "max": max, "abs": abs, "sqrt": math.sqrt}
CMP = {"<": lambda a, b: a < b, "<=": lambda a, b: a <= b, ">": lambda a, b: a > b,
       ">=": lambda a, b: a >= b, "==": lambda a, b: a == b, "!=": lambda a, b: a != b}


class CalcError(Exception):
    def __init__(self, msg, pos=None):
        super().__init__(msg)
        self.pos = pos


def _tokenize(text):
    toks = []
    for m in _TOKEN.finditer(text):
        num, name, op = m.groups()
        if num is not None:
            toks.append(("num", float(num) if "." in num else int(num), m.start(1)))
        elif name is not None:
            toks.append(("name", name, m.start(2)))
        elif op is not None and not op.isspace():
            if op not in "+-*/%(),<>" and op not in ("**", "<=", ">=", "==", "!="):
                raise CalcError(f"bad character {op!r}", m.start(3))
            toks.append(("op", op, m.start(3)))
    toks.append(("end", None, len(text)))
    return toks


class _Parser:
    def __init__(self, text, env):
        self.toks = _tokenize(text)
        self.i = 0
        self.env = env

    def peek(self):
        return self.toks[self.i][:2]

    def pos(self):
        return self.toks[self.i][2]

    def take(self, kind=None, value=None):
        tok = self.toks[self.i]
        if (kind and tok[0] != kind) or (value and tok[1] != value):
            raise CalcError(f"expected {value or kind}, got {tok[1]!r}", tok[2])
        self.i += 1
        return tok[:2]

    def comparison(self):
        v = self.expr()
        k, op = self.peek()
        if k == "op" and op in CMP:
            self.take()
            r = self.expr()
            v = int(CMP[op](v, r))
            k2, op2 = self.peek()
            if k2 == "op" and op2 in CMP:
                raise CalcError("comparisons are non-associative", self.pos())
        return v

    def expr(self):
        v = self.term()
        while self.peek() in (("op", "+"), ("op", "-")):
            op = self.take()[1]
            r = self.term()
            v = v + r if op == "+" else v - r
        return v

    def term(self):
        v = self.unary()
        while self.peek() in (("op", "*"), ("op", "/"), ("op", "%")):
            op = self.take()[1]
            r = self.unary()
            if op == "*":
                v = v * r
            else:
                if r == 0:
                    raise CalcError("division by zero")
                v = v / r if op == "/" else v % r
        return v

    def unary(self):
        if self.peek() == ("op", "-"):
            self.take()
            return -self.unary()
        if self.peek() == ("op", "+"):
            self.take()
            return self.unary()
        return self.power()

    def power(self):
        v = self.atom()
        if self.peek() == ("op", "**"):
            self.take()
            return v ** self.unary()
        return v

    def atom(self):
        kind, val = self.peek()
        pos = self.pos()
        if kind == "num":
            self.take()
            return val
        if kind == "name":
            self.take()
            if self.peek() == ("op", "("):
                self.take()
                args = [self.comparison()]
                while self.peek() == ("op", ","):
                    self.take()
                    args.append(self.comparison())
                self.take("op", ")")
                if val not in FUNCS:
                    raise CalcError(f"unknown function {val}", pos)
                return FUNCS[val](*args)
            if val not in self.env:
                raise CalcError(f"unknown variable {val}", pos)
            return self.env[val]
        if (kind, val) == ("op", "("):
            self.take()
            v = self.comparison()
            self.take("op", ")")
            return v
        raise CalcError(f"unexpected {val!r}", pos)


def evaluate(text, env=None):
    p = _Parser(text, env or {})
    v = p.comparison()
    if p.peek()[0] != "end":
        raise CalcError(f"trailing input {p.peek()[1]!r}", p.pos())
    return v
```
