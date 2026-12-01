

```python
"""Small arithmetic expression evaluator (recursive descent)."""
import math
import re

__all__ = ["CalcError", "evaluate"]

_TOKEN = re.compile(
    r"\s*(?:(\d+\.\d*|\.\d+|\d+)|([A-Za-z_]\w*)|(<=|>=|==|!=|\*\*|.)"
    ")"
)
FUNCS = {"min": min, "max": max, "abs": abs, "sqrt": math.sqrt}

_OPS = {
    "+", "-", "*", "/", "%", "(", ")", ",",
    "<", "<=", ">", ">=", "==", "!=",
}

_COMP_OPS = {
    ("op", "<"),
    ("op", "<="),
    ("op", ">"),
    ("op", ">="),
    ("op", "=="),
    ("op", "!="),
}


class CalcError(Exception):
    def __init__(self, message, pos=None):
        super().__init__(message)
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
            pos = m.start(3)
            if op not in _OPS:
                raise CalcError(f"bad character {op!r}", pos)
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
        if (kind is not None and tok[0] != kind) or (value is not None and tok[1] != value):
            raise CalcError(f"expected {value or kind}, got {tok[1]!r}", tok[2])
        self.i += 1
        return tok

    def expr(self):
        return self.comparison()

    def comparison(self):
        v, pos = self.additive()
        if self.peek()[:2] in _COMP_OPS:
            op = self.take()[1]
            r, r_pos = self.additive()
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
            else:
                v = 1 if v != r else 0
            if self.peek()[:2] in _COMP_OPS:
                raise CalcError("non-associative comparison", self.peek()[2])
            pos = r_pos
        return v, pos

    def additive(self):
        v, pos = self.term()
        while self.peek()[:2] in (("op", "+"), ("op", "-")):
            op = self.take()[1]
            r, r_pos = self.term()
            v = v + r if op == "+" else v - r
            pos = r_pos
        return v, pos

    def term(self):
        v, pos = self.unary()
        while self.peek()[:2] in (("op", "*"), ("op", "/"), ("op", "%")):
            op = self.take()[1]
            r, r_pos = self.unary()
            if op == "*":
                v = v * r
            elif op == "/":
                if r == 0:
                    raise CalcError("division by zero", r_pos)
                v = v / r
            else:
                if r == 0:
                    raise CalcError("division by zero", r_pos)
                v = v % r
            pos = r_pos
        return v, pos

    def unary(self):
        tok = self.peek()
        if tok[:2] == ("op", "-"):
            self.take()
            v, pos = self.unary()
            return -v, pos
        if tok[:2] == ("op", "+"):
            self.take()
            return self.unary()
        return self.power()

    def power(self):
        v, pos = self.atom()
        if self.peek()[:2] == ("op", "**"):
            self.take()
            e, e_pos = self.unary()
            try:
                v = v ** e
            except ZeroDivisionError:
                raise CalcError("division by zero", pos) from None
            pos = e_pos
        return v, pos

    def atom(self):
        kind, val, pos = self.peek()
        if kind == "num":
            self.take()
            return val, pos
        if kind == "name":
            self.take()
            if self.peek()[:2] == ("op", "("):
                self.take()
                args = []
                v, arg_pos = self.expr()
                args.append(v)
                while self.peek()[:2] == ("op", ","):
                    self.take()
                    v, arg_pos = self.expr()
                    args.append(v)
                self.take("op", ")")
                if val not in FUNCS:
                    raise CalcError(f"unknown function {val}", pos)
                return FUNCS[val](*args), arg_pos
            if val not in self.env:
                raise CalcError(f"unknown variable {val}", pos)
            return self.env[val], pos
        if (kind, val) == ("op", "("):
            self.take()
            v, inner_pos = self.expr()
            self.take("op", ")")
            return v, inner_pos
        raise CalcError(f"unexpected {val!r}", pos)


def evaluate(text, env=None):
    p = _Parser(text, env or {})
    v, _ = p.expr()
    if p.peek()[0] != "end":
        raise CalcError(f"trailing input {p.peek()[1]!r}", p.peek()[2])
    return v
```