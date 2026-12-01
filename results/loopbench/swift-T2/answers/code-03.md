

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
        pos = m.start()
        if num is not None:
            toks.append(("num", float(num) if "." in num else int(num), pos))
        elif name is not None:
            toks.append(("name", name, pos))
        elif op is not None and not op.isspace():
            if op not in "+-*/(),%<>=!":
                e = CalcError(f"bad character {op!r}")
                e.pos = pos
                raise e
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
            e = CalcError(f"expected {value or kind}, got {tok[1]!r}")
            e.pos = tok[2]
            raise e
        self.i += 1
        return tok

    def expr(self):
        return self.cmp()

    def cmp(self):
        v = self.arith()
        if self.peek()[0] == "op" and self.peek()[1] in ("<", "<=", ">", ">=", "==", "!="):
            op = self.take()[1]
            r = self.arith()
            if op == "<":
                v = 1 if v < r else 0
            elif op == "<=":
                v = 1 if v <= r else 0
            elif op == ">":
                v = 1 if v > r else 0
            elif op == ">=":
                v = 1 if v >= r else 0
            elif op == "==":
                v = 1 if v == r else 0
            elif op == "!=":
                v = 1 if v != r else 0
            if self.peek()[0] == "op" and self.peek()[1] in ("<", "<=", ">", ">=", "==", "!="):
                e = CalcError("non-associative comparison")
                e.pos = self.peek()[2]
                raise e
        return v

    def arith(self):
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
                    raise CalcError("division by zero")
                v = v / r
            else:
                if r == 0:
                    raise CalcError("modulo by zero")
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
        e = CalcError(f"unexpected {val!r}")
        e.pos = pos
        raise e


def evaluate(text, env=None):
    p = _Parser(text, env or {})
    v = p.expr()
    if p.peek()[0] != "end":
        e = CalcError(f"trailing input {p.peek()[1]!r}")
        e.pos = p.peek()[2]
        raise e
    return v
```