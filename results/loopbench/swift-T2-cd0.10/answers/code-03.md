

```python
"""Small arithmetic expression evaluator (recursive descent)."""
import math
import re

__all__ = ["CalcError", "evaluate"]

_TOKEN = re.compile(r"\s*(?:(\d+\.\d*|\.\d+|\d+)|([A-Za-z_]\w*)|(.))")
FUNCS = {"min": min, "max": max, "abs": abs, "sqrt": math.sqrt}


class CalcError(Exception):
    def __init__(self, msg, pos=None):
        super().__init__(msg)
        self.pos = pos


def _tokenize(text):
    toks = []
    for m in _TOKEN.finditer(text):
        num, name, op = m.groups()
        pos = m.start()
        if num is not None:
            toks.append(("num", float(num) if "." in num else int(num), pos))
        elif name is not None:
            toks.append(("name", name, pos))
        elif op is not None and not op.isspace():
            if op not in "+-*/(),%<>=!":
                raise CalcError(f"bad character {op!r}", pos)
            if op == "<=":
                toks.append(("op", "<=", pos))
            elif op == ">=":
                toks.append(("op", ">=", pos))
            elif op == "==":
                toks.append(("op", "==", pos))
            elif op == "!=":
                toks.append(("op", "!=", pos))
            elif op == "**":
                toks.append(("op", "**", pos))
            else:
                toks.append(("op", op, pos))
    toks.append(("end", None, len(text)))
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
            raise CalcError(f"expected {value or kind}, got {tok[1]!r}", tok[2])
        self.i += 1
        return tok

    def comparison(self):
        v = self.expr()
        kind, val, pos = self.peek()
        if kind == "op" and val in ("<", "<=", ">", ">=", "==", "!="):
            self.take()
            r = self.expr()
            if val == "<":
                v = 1 if v < r else 0
            elif val == "<=":
                v = 1 if v <= r else 0
            elif val == ">":
                v = 1 if v > r else 0
            elif val == ">=":
                v = 1 if v >= r else 0
            elif val == "==":
                v = 1 if v == r else 0
            else:
                v = 1 if v != r else 0
            kind, val, pos = self.peek()
            if kind == "op" and val in ("<", "<=", ">", ">=", "==", "!="):
                raise CalcError(f"non-associative comparison {val!r}", pos)
        return v

    def expr(self):
        v = self.term()
        while self.peek() in (("op", "+"), ("op", "-")):
            op = self.take()[1]
            r = self.term()
            v = v + r if op == "+" else v - r
        return v

    def term(self):
        v = self.power()
        while self.peek() in (("op", "*"), ("op", "/"), ("op", "%")):
            op = self.take()[1]
            r = self.power()
            if op == "*":
                v = v * r
            elif op == "/":
                if r == 0:
                    raise CalcError("division by zero", self.toks[self.i - 1][2])
                v = v / r
            else:
                if r == 0:
                    raise CalcError("modulo by zero", self.toks[self.i - 1][2])
                v = v % r
        return v

    def power(self):
        v = self.unary()
        if self.peek() == ("op", "**"):
            self.take()
            r = self.power()
            v = v ** r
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
        kind, val, pos = self.peek()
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
        raise CalcError(f"trailing input {p.peek()[1]!r}", p.peek()[2])
    return v
```