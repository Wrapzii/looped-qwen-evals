

```python
"""Small arithmetic expression evaluator (recursive descent)."""
import math
import re

__all__ = ["CalcError", "evaluate"]

_TOKEN = re.compile(r"\s*(?:(\d+\.\d*|\.\d+|\d+)|([A-Za-z_]\w*)|(.+?))")
FUNCS = {"min": min, "max": max, "abs": abs, "sqrt": math.sqrt}

# Multi-character operators that must be matched before single-character ones
_OPS = ["**", "<=", ">=", "==", "!=", "+", "-", "*", "/", "%", "<", ">", "=", "(", ")", ","]


class CalcError(Exception):
    def __init__(self, msg, pos=None):
        super().__init__(msg)
        self.pos = pos


def _tokenize(text):
    toks = []
    i = 0
    n = len(text)
    while i < n:
        # Skip whitespace
        if text[i].isspace():
            i += 1
            continue
        # Numbers
        m = re.match(r"\d+\.\d*|\.\d+|\d+", text[i:])
        if m:
            s = m.group(0)
            toks.append(("num", float(s) if "." in s else int(s), i))
            i += len(s)
            continue
        # Names
        m = re.match(r"[A-Za-z_]\w*", text[i:])
        if m:
            s = m.group(0)
            toks.append(("name", s, i))
            i += len(s)
            continue
        # Operators (try longest first)
        matched = False
        for op in _OPS:
            if text.startswith(op, i):
                toks.append(("op", op, i))
                i += len(op)
                matched = True
                break
        if not matched:
            raise CalcError(f"bad character {text[i]!r}", i)
    toks.append(("end", None, n))
    return toks


class _Parser:
    def __init__(self, text, env):
        self.toks = _tokenize(text)
        self.i = 0
        self.env = env
        self.text = text

    def peek(self):
        if self.i < len(self.toks):
            return self.toks[self.i]
        return ("end", None, len(self.text))

    def take(self, kind=None, value=None):
        tok = self.toks[self.i] if self.i < len(self.toks) else ("end", None, len(self.text))
        if (kind and tok[0] != kind) or (value and tok[1] != value):
            raise CalcError(f"expected {value or kind}, got {tok[1]!r}", tok[2] if len(tok) > 2 else len(self.text))
        self.i += 1
        return tok

    def _pos(self, tok):
        return tok[2] if len(tok) > 2 else len(self.text)

    def expr(self):
        return self.cmp()

    def cmp(self):
        left = self.additive()
        op = self.peek()
        if op[0] == "op" and op[1] in ("<", "<=", ">", ">=", "==", "!="):
            self.take()
            right = self.additive()
            # Non-associative: next token must not be another comparison op
            nxt = self.peek()
            if nxt[0] == "op" and nxt[1] in ("<", "<=", ">", ">=", "==", "!="):
                raise CalcError(f"non-associative comparison", self._pos(nxt))
            if op[1] == "<":
                return 1 if left < right else 0
            if op[1] == "<=":
                return 1 if left <= right else 0
            if op[1] == ">":
                return 1 if left > right else 0
            if op[1] == ">=":
                return 1 if left >= right else 0
            if op[1] == "==":
                return 1 if left == right else 0
            if op[1] == "!=":
                return 1 if left != right else 0
        return left

    def additive(self):
        v = self.term()
        while self.peek()[0] == "op" and self.peek()[1] in ("+", "-"):
            op = self.take()[1]
            r = self.term()
            v = v + r if op == "+" else v - r
        return v

    def term(self):
        v = self.power()
        while self.peek()[0] == "op" and self.peek()[1] in ("*", "/", "%"):
            op = self.take()[1]
            r = self.power()
            if op == "*":
                v = v * r
            elif op == "/":
                if r == 0:
                    raise CalcError("division by zero", self._pos(self.peek()))
                v = v / r
            else:  # %
                if r == 0:
                    raise CalcError("modulo by zero", self._pos(self.peek()))
                v = v % r
        return v

    def power(self):
        # Right-associative: base ** exponent
        base = self.unary()
        if self.peek()[0] == "op" and self.peek()[1] == "**":
            self.take()
            exp = self.power()
            return base ** exp
        return base

    def unary(self):
        if self.peek() == ("op", "-", self.peek()[2]) if len(self.peek()) > 2 else self.peek()[:2] == ("op", "-"):
            self.take()
            return -self.unary()
        if self.peek()[:2] == ("op", "+"):
            self.take()
            return self.unary()
        return self.atom()

    def atom(self):
        kind, val, pos = self.peek()[:3] if len(self.peek()) >= 3 else (self.peek()[0], self.peek()[1], len(self.text))
        if kind == "num":
            self.take()
            return val
        if kind == "name":
            self.take()
            if self.peek()[:2] == ("op", "("):
                self.take()
                args = [self.expr()]
                while self.peek()[:2] == ("op", ","):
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
            v = self.expr()
            self.take("op", ")")
            return v
        raise CalcError(f"unexpected {val!r}", pos)


def evaluate(text, env=None):
    p = _Parser(text, env or {})
    v = p.expr()
    if p.peek()[0] != "end":
        raise CalcError(f"trailing input {p.peek()[1]!r}", p._pos(p.peek()))
    return v
```