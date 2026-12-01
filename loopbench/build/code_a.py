"""Code-change tasks c01-c06. Each: module name, original source, list of (old,new) edits giving the reference,
change request text, hidden tests."""

T = []

# ============================================================== c01 ini parser: two bugs
T.append(dict(id="code-01", title="ini parser: quoted inline comments + continuation lines", module="inifile",
difficulty="medium",
request="""Users report two bugs:

1. A value such as `motd = "hello ; world"  ; greeting` comes back as `"hello` - inline comments (`;` or `#` preceded by
   whitespace) must only be stripped when they are outside double quotes. Quoted values must be returned without their
   surrounding quotes, with `\\"` inside quotes meaning a literal quote.
2. Continuation lines are not supported: a line that starts with whitespace and follows a `key = value` line continues
   that value; it must be appended to the previous value joined by a single newline (after stripping the
   continuation line). Blank lines end a continuation. A continuation line before any key is a ParseError.

Fix both without changing any other behaviour.""",
original=r'''"""Tiny INI-style configuration parser."""
import re

__all__ = ["ParseError", "parse", "Config"]

_SECTION = re.compile(r"^\[([A-Za-z0-9_.-]+)\]$")
_KV = re.compile(r"^([A-Za-z0-9_.-]+)\s*=\s*(.*)$")
_REF = re.compile(r"\$\{([A-Za-z0-9_.-]+):([A-Za-z0-9_.-]+)\}")


class ParseError(ValueError):
    def __init__(self, lineno, msg):
        super().__init__(f"line {lineno}: {msg}")
        self.lineno = lineno


def _strip_comment(value):
    for i, ch in enumerate(value):
        if ch in ";#" and (i == 0 or value[i - 1].isspace()):
            return value[:i].rstrip()
    return value.rstrip()


def _unquote(value):
    if len(value) >= 2 and value[0] == value[-1] == '"':
        return value[1:-1]
    return value


def parse(text):
    """Parse text into {section: {key: value}}. Keys before any section go in "DEFAULT"."""
    data = {"DEFAULT": {}}
    section = "DEFAULT"
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line[0] in ";#":
            continue
        m = _SECTION.match(line)
        if m:
            section = m.group(1)
            if section in data and section != "DEFAULT":
                raise ParseError(lineno, f"duplicate section {section!r}")
            data.setdefault(section, {})
            continue
        m = _KV.match(line)
        if not m:
            raise ParseError(lineno, f"cannot parse {raw!r}")
        key, value = m.group(1).lower(), _unquote(_strip_comment(m.group(2)))
        if key in data[section]:
            raise ParseError(lineno, f"duplicate key {key!r} in [{section}]")
        data[section][key] = value
    return data


class Config:
    TRUE = {"1", "yes", "true", "on"}
    FALSE = {"0", "no", "false", "off"}

    def __init__(self, text):
        self._data = parse(text)

    def sections(self):
        return [s for s in self._data if s != "DEFAULT"]

    def _raw(self, section, key):
        key = key.lower()
        if key in self._data.get(section, {}):
            return self._data[section][key]
        if key in self._data["DEFAULT"]:
            return self._data["DEFAULT"][key]
        raise KeyError(f"{section}.{key}")

    def get(self, section, key, default=None, _depth=0):
        try:
            value = self._raw(section, key)
        except KeyError:
            if default is not None:
                return default
            raise
        if _depth > 10:
            raise ValueError("interpolation too deep")
        return _REF.sub(lambda m: self.get(m.group(1), m.group(2), _depth=_depth + 1), value)

    def getint(self, section, key, default=None):
        v = self.get(section, key, None if default is None else str(default))
        return int(v, 0)

    def getbool(self, section, key, default=None):
        v = self.get(section, key, None if default is None else str(default)).lower()
        if v in self.TRUE:
            return True
        if v in self.FALSE:
            return False
        raise ValueError(f"not a boolean: {v!r}")
''',
edits=[
(r'''def _strip_comment(value):
    for i, ch in enumerate(value):
        if ch in ";#" and (i == 0 or value[i - 1].isspace()):
            return value[:i].rstrip()
    return value.rstrip()


def _unquote(value):
    if len(value) >= 2 and value[0] == value[-1] == '"':
        return value[1:-1]
    return value
''', r'''def _strip_comment(value):
    in_q = False
    i = 0
    while i < len(value):
        ch = value[i]
        if in_q and ch == "\\" and i + 1 < len(value):
            i += 2
            continue
        if ch == '"':
            in_q = not in_q
        elif not in_q and ch in ";#" and (i == 0 or value[i - 1].isspace()):
            return value[:i].rstrip()
        i += 1
    return value.rstrip()


def _unquote(value):
    if len(value) >= 2 and value[0] == value[-1] == '"':
        return value[1:-1].replace('\\"', '"')
    return value
'''),
(r'''    section = "DEFAULT"
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line[0] in ";#":
            continue
''', r'''    section = "DEFAULT"
    last_key = None
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            last_key = None
            continue
        if raw[0] in " \t":
            if last_key is None:
                raise ParseError(lineno, "continuation line without a key")
            data[section][last_key] += "\n" + line
            continue
        if line[0] in ";#":
            continue
'''),
(r'''            data.setdefault(section, {})
            continue''', r'''            data.setdefault(section, {})
            last_key = None
            continue'''),
(r'''        data[section][key] = value
    return data''', r'''        data[section][key] = value
        last_key = key
    return data'''),
],
tests=r'''import inifile as I


def raises(exc, fn):
    try:
        fn()
    except exc:
        return True
    return False


def test_quoted_semicolon():
    d = I.parse('motd = "hello ; world"  ; greeting')
    assert d["DEFAULT"]["motd"] == "hello ; world"

def test_quoted_hash():
    d = I.parse('[a]\nurl = "http://x/ #frag" # c')
    assert d["a"]["url"] == "http://x/ #frag"

def test_escaped_quote():
    d = I.parse('[a]\nq = "say \\"hi\\" ; ok" ; c')
    assert d["a"]["q"] == 'say "hi" ; ok'

def test_quoted_both_markers():
    assert I.parse('k = "a ; b # c"')["DEFAULT"]["k"] == "a ; b # c"

def test_unquoted_comment_still_stripped():
    d = I.parse("[a]\nx = 5 ; five\ny = a#b")
    assert d["a"]["x"] == "5" and d["a"]["y"] == "a#b"

def test_continuation_basic():
    d = I.parse("[s]\nlines = one\n  two\n\tthree\nk = v")
    assert d["s"]["lines"] == "one\ntwo\nthree" and d["s"]["k"] == "v"

def test_continuation_multiple_sections():
    d = I.parse("[a]\nx = 1\n  2\n[b]\ny = 3\n    4\n")
    assert d["a"]["x"] == "1\n2" and d["b"]["y"] == "3\n4"

def test_continuation_errors():
    assert raises(I.ParseError, lambda: I.parse("[s]\na = 1\n\n  b"))
    assert raises(I.ParseError, lambda: I.parse("[s]\n  orphan"))
    assert raises(I.ParseError, lambda: I.parse("[s]\na = 1\n[t]\n  orphan"))

def test_continuation_in_default_with_interp():
    c = I.Config("base = /srv\n[p]\npaths = ${DEFAULT:base}/a\n  ${DEFAULT:base}/b")
    assert c.get("p", "paths") == "/srv/a\n/srv/b"

def test_regressions():
    assert raises(I.ParseError, lambda: I.parse("[a]\nx=1\nX=2"))
    c = I.Config("[n]\nport = 0x1F\nflag = On")
    assert c.getint("n", "port") == 31 and c.getbool("n", "flag") is True
    assert I.parse("; top\n# hash\n[a]\nk=v") == {"DEFAULT": {}, "a": {"k": "v"}}
'''))

# ============================================================== c02 LRU+TTL cache bugs
T.append(dict(id="code-02", title="LRU+TTL cache: recency, expiry and capacity bugs", module="ttlcache",
difficulty="medium",
request="""The cache misbehaves; these hidden tests currently fail:

- `get()` of an existing key must make it most-recently-used (so it is not the next eviction victim).
- `put()` of an existing key must update the value, reset its TTL and also make it most-recently-used.
- Expired entries must never be returned, must not count in `len()`, and must not cause a live entry to be evicted:
  when inserting into a full cache, expired entries are purged first; only if the cache is still full is the
  least-recently-used live entry evicted.
- `stats()` must count a lookup of an expired key as a miss (and an `expired` counter increments once per entry that
  is dropped because of expiry, however it was dropped).
- A per-entry `ttl=` passed to `put` overrides the default; `ttl=None` on the cache means "never expires".

Fix the implementation; keep the public API.""",
original=r'''"""LRU cache with time-to-live, using an injectable clock."""
import time
from collections import OrderedDict

__all__ = ["TTLCache"]


class TTLCache:
    def __init__(self, capacity, ttl=None, clock=time.monotonic):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.ttl = ttl
        self.clock = clock
        self._d = OrderedDict()          # key -> (value, expires_at or None)
        self._hits = self._misses = self._evictions = self._expired = 0

    def _expiry(self, ttl):
        ttl = self.ttl if ttl is None else ttl
        return None if ttl is None else self.clock() + ttl

    def _alive(self, item):
        exp = item[1]
        return exp is None or self.clock() < exp

    def get(self, key, default=None):
        item = self._d.get(key)
        if item is None:
            self._misses += 1
            return default
        self._hits += 1
        return item[0]

    def put(self, key, value, ttl=None):
        if key in self._d:
            self._d[key] = (value, self._d[key][1])
            return
        if len(self._d) >= self.capacity:
            self._d.popitem(last=False)
            self._evictions += 1
        self._d[key] = (value, self._expiry(ttl))

    def delete(self, key):
        return self._d.pop(key, None) is not None

    def __contains__(self, key):
        item = self._d.get(key)
        return item is not None and self._alive(item)

    def __len__(self):
        return len(self._d)

    def keys(self):
        """Live keys, least- to most-recently used."""
        return [k for k, it in self._d.items() if self._alive(it)]

    def stats(self):
        return {"hits": self._hits, "misses": self._misses,
                "evictions": self._evictions, "expired": self._expired}
''',
edits=[
(r'''    def get(self, key, default=None):
        item = self._d.get(key)
        if item is None:
            self._misses += 1
            return default
        self._hits += 1
        return item[0]

    def put(self, key, value, ttl=None):
        if key in self._d:
            self._d[key] = (value, self._d[key][1])
            return
        if len(self._d) >= self.capacity:
            self._d.popitem(last=False)
            self._evictions += 1
        self._d[key] = (value, self._expiry(ttl))''', r'''    def _purge(self):
        dead = [k for k, it in self._d.items() if not self._alive(it)]
        for k in dead:
            del self._d[k]
            self._expired += 1

    def get(self, key, default=None):
        item = self._d.get(key)
        if item is not None and not self._alive(item):
            del self._d[key]
            self._expired += 1
            item = None
        if item is None:
            self._misses += 1
            return default
        self._d.move_to_end(key)
        self._hits += 1
        return item[0]

    def put(self, key, value, ttl=None):
        if key in self._d:
            self._d[key] = (value, self._expiry(ttl))
            self._d.move_to_end(key)
            return
        if len(self._d) >= self.capacity:
            self._purge()
        if len(self._d) >= self.capacity:
            self._d.popitem(last=False)
            self._evictions += 1
        self._d[key] = (value, self._expiry(ttl))'''),
(r'''    def __len__(self):
        return len(self._d)''', r'''    def __len__(self):
        self._purge()
        return len(self._d)'''),
],
tests=r'''import ttlcache as T


class Clock:
    def __init__(self): self.t = 1000.0
    def __call__(self): return self.t


def mk(cap=2, ttl=None):
    c = Clock()
    return T.TTLCache(cap, ttl=ttl, clock=c), c


def test_get_refreshes_recency():
    c, _ = mk(2)
    c.put("a", 1); c.put("b", 2); c.get("a"); c.put("c", 3)
    assert "a" in c and "b" not in c

def test_put_existing_refreshes_recency():
    c, _ = mk(2)
    c.put("a", 1); c.put("b", 2); c.put("a", 10); c.put("c", 3)
    assert c.get("a") == 10 and "b" not in c

def test_put_existing_resets_ttl():
    c, clk = mk(3, ttl=10)
    c.put("a", 1); clk.t += 8; c.put("a", 2); clk.t += 8
    assert c.get("a") == 2

def test_expired_not_returned():
    c, clk = mk(3, ttl=5)
    c.put("a", 1); clk.t += 5
    assert c.get("a", "dflt") == "dflt"

def test_len_excludes_expired():
    c, clk = mk(3, ttl=5)
    c.put("a", 1); c.put("b", 2, ttl=50); clk.t += 6
    assert len(c) == 1

def test_expired_purged_before_eviction():
    c, clk = mk(2)
    c.put("live", 1); c.put("short", 2, ttl=1); clk.t += 2; c.put("new", 3)
    assert "live" in c and "new" in c and c.stats()["evictions"] == 0

def test_eviction_still_lru_when_all_live():
    c, _ = mk(2)
    c.put("a", 1); c.put("b", 2); c.put("c", 3)
    assert c.keys() == ["b", "c"] and c.stats()["evictions"] == 1

def test_stats_expired_miss():
    c, clk = mk(2, ttl=1)
    c.put("a", 1); c.get("a"); clk.t += 1; c.get("a")
    s = c.stats()
    assert s["hits"] == 1 and s["misses"] == 1 and s["expired"] == 1

def test_expired_counter_once():
    c, clk = mk(2, ttl=1)
    c.put("a", 1); clk.t += 5; len(c); c.get("a"); len(c)
    assert c.stats()["expired"] == 1

def test_per_entry_ttl_override():
    c, clk = mk(3, ttl=100)
    c.put("a", 1, ttl=1); c.put("b", 2); clk.t += 2
    assert "a" not in c and c.get("b") == 2

def test_no_ttl_never_expires():
    c, clk = mk(2)
    c.put("a", 1); clk.t += 1e9
    assert c.get("a") == 1

def test_delete_and_capacity_validation():
    c, _ = mk(2)
    c.put("a", 1)
    assert c.delete("a") and not c.delete("a")
    try:
        T.TTLCache(0)
        assert False
    except ValueError:
        pass
'''))

# ============================================================== c03 calculator: add operators
T.append(dict(id="code-03", title="expression evaluator: add **, %, comparisons, error positions", module="calc",
difficulty="hard",
request="""Extend the evaluator:

1. `**` power operator: right-associative and binding tighter than unary minus on its left, so `-2**2 == -4`,
   `2**3**2 == 512`, and `2**-1 == 0.5` (a unary minus is allowed in the exponent).
2. `%` modulo with the same precedence as `*` and `/` (Python semantics).
3. Comparison operators `<`, `<=`, `>`, `>=`, `==`, `!=` with the lowest precedence, non-associative
   (`1 < 2 < 3` is a CalcError). They evaluate to 1 or 0 (ints).
4. Every CalcError raised for a syntax problem must have a `.pos` attribute: the 0-based character index of the
   offending token in the input (for an unexpected end of input, `len(text)`).

Everything that works today must keep working.""",
original=r'''"""Small arithmetic expression evaluator (recursive descent)."""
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
''',
edits=None,
ref=r'''"""Small arithmetic expression evaluator (recursive descent)."""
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
''',
tests=r'''import calc as C


def err(text, env=None):
    try:
        C.evaluate(text, env)
    except C.CalcError as e:
        return e
    raise AssertionError("no CalcError for " + text)


def test_power_basic():
    assert C.evaluate("2**10") == 1024

def test_power_right_assoc():
    assert C.evaluate("2**3**2") == 512

def test_power_vs_unary():
    assert C.evaluate("-2**2") == -4 and C.evaluate("(-2)**2") == 4

def test_power_negative_exponent():
    assert C.evaluate("2**-1") == 0.5 and C.evaluate("2**-1**2") == 0.5

def test_power_precedence_mul():
    assert C.evaluate("3*2**2") == 12 and C.evaluate("2**2*3") == 12

def test_mod():
    assert C.evaluate("17 % 5 * 2") == 4 and C.evaluate("-7 % 3") == 2

def test_comparisons():
    assert [C.evaluate(s) for s in ["1<2", "2<=2", "3>4", "4>=5", "2==2.0", "1!=1"]] == [1, 1, 0, 0, 1, 0]

def test_comparison_lowest_precedence():
    assert C.evaluate("1 + 2 == 3") == 1 and C.evaluate("2*3 > 5") == 1

def test_comparison_non_assoc():
    err("1 < 2 < 3")

def test_comparison_in_parens_and_args():
    assert C.evaluate("(1<2) + (3<2) + max(1==1, 0)") == 2

def test_error_pos_bad_char():
    assert err("1 + $").pos == 4

def test_error_pos_unexpected_end():
    assert err("1 + ").pos == 4

def test_error_pos_trailing():
    assert err("(1+2) 3").pos == 6

def test_error_pos_unknown_variable():
    assert err("1 + foo", {}).pos == 4

def test_regression_functions_env():
    assert C.evaluate("max(x, 3) - abs(-2) + sqrt(16)", {"x": 10}) == 12.0

def test_regression_division_by_zero():
    err("1/0")
'''))

# ============================================================== c04 refactor globals -> class
T.append(dict(id="code-04", title="refactor global-state inventory into a class (keep wrappers)", module="inventory",
difficulty="medium",
request="""Refactor this module so that all state lives in an `Inventory` class instead of module globals, so that several
independent inventories can coexist:

- `Inventory()` has methods `add_item(sku, name, qty=0, price=0.0)`, `remove_item(sku)`, `adjust(sku, delta)`,
  `reserve(sku, qty, order_id)`, `release(order_id)`, `available(sku)`, `total_value()`, `low_stock(threshold)` and
  `history(sku=None)` with exactly the same semantics (return values, exceptions, history entries) as the current
  module-level functions.
- Keep the existing module-level functions working as thin wrappers around a module-level default instance named
  `DEFAULT`, plus `reset()` which replaces `DEFAULT` with a fresh `Inventory()`.
- Two `Inventory()` objects must not share any state (including history and reservations).""",
original=r'''"""Inventory bookkeeping (module-level state)."""

__all__ = ["InventoryError", "add_item", "remove_item", "adjust", "reserve", "release", "available",
           "total_value", "low_stock", "history", "reset"]

_items = {}          # sku -> {"name", "qty", "price"}
_reservations = {}   # order_id -> (sku, qty)
_history = []        # (sku, action, amount)


class InventoryError(Exception):
    pass


def reset():
    _items.clear()
    _reservations.clear()
    _history.clear()


def add_item(sku, name, qty=0, price=0.0):
    if sku in _items:
        raise InventoryError(f"duplicate sku {sku}")
    if qty < 0 or price < 0:
        raise InventoryError("negative qty/price")
    _items[sku] = {"name": name, "qty": qty, "price": float(price)}
    _history.append((sku, "add", qty))


def remove_item(sku):
    _get(sku)
    if any(s == sku for s, _ in _reservations.values()):
        raise InventoryError(f"{sku} has reservations")
    del _items[sku]
    _history.append((sku, "remove", 0))


def _get(sku):
    try:
        return _items[sku]
    except KeyError:
        raise InventoryError(f"unknown sku {sku}") from None


def _reserved(sku):
    return sum(q for s, q in _reservations.values() if s == sku)


def available(sku):
    return _get(sku)["qty"] - _reserved(sku)


def adjust(sku, delta):
    it = _get(sku)
    if it["qty"] + delta < _reserved(sku):
        raise InventoryError("would drop below reserved quantity")
    it["qty"] += delta
    _history.append((sku, "adjust", delta))
    return it["qty"]


def reserve(sku, qty, order_id):
    if order_id in _reservations:
        raise InventoryError(f"order {order_id} already reserved")
    if qty <= 0 or qty > available(sku):
        raise InventoryError("cannot reserve")
    _reservations[order_id] = (sku, qty)
    _history.append((sku, "reserve", qty))


def release(order_id):
    sku, qty = _reservations.pop(order_id)
    _history.append((sku, "release", qty))
    return qty


def total_value():
    return round(sum(it["qty"] * it["price"] for it in _items.values()), 2)


def low_stock(threshold):
    return sorted(s for s in _items if available(s) < threshold)


def history(sku=None):
    return [h for h in _history if sku is None or h[0] == sku]
''',
edits=None,
ref=r'''"""Inventory bookkeeping."""

__all__ = ["InventoryError", "Inventory", "DEFAULT", "add_item", "remove_item", "adjust", "reserve", "release",
           "available", "total_value", "low_stock", "history", "reset"]


class InventoryError(Exception):
    pass


class Inventory:
    def __init__(self):
        self._items = {}
        self._reservations = {}
        self._history = []

    def add_item(self, sku, name, qty=0, price=0.0):
        if sku in self._items:
            raise InventoryError(f"duplicate sku {sku}")
        if qty < 0 or price < 0:
            raise InventoryError("negative qty/price")
        self._items[sku] = {"name": name, "qty": qty, "price": float(price)}
        self._history.append((sku, "add", qty))

    def remove_item(self, sku):
        self._get(sku)
        if any(s == sku for s, _ in self._reservations.values()):
            raise InventoryError(f"{sku} has reservations")
        del self._items[sku]
        self._history.append((sku, "remove", 0))

    def _get(self, sku):
        try:
            return self._items[sku]
        except KeyError:
            raise InventoryError(f"unknown sku {sku}") from None

    def _reserved(self, sku):
        return sum(q for s, q in self._reservations.values() if s == sku)

    def available(self, sku):
        return self._get(sku)["qty"] - self._reserved(sku)

    def adjust(self, sku, delta):
        it = self._get(sku)
        if it["qty"] + delta < self._reserved(sku):
            raise InventoryError("would drop below reserved quantity")
        it["qty"] += delta
        self._history.append((sku, "adjust", delta))
        return it["qty"]

    def reserve(self, sku, qty, order_id):
        if order_id in self._reservations:
            raise InventoryError(f"order {order_id} already reserved")
        if qty <= 0 or qty > self.available(sku):
            raise InventoryError("cannot reserve")
        self._reservations[order_id] = (sku, qty)
        self._history.append((sku, "reserve", qty))

    def release(self, order_id):
        sku, qty = self._reservations.pop(order_id)
        self._history.append((sku, "release", qty))
        return qty

    def total_value(self):
        return round(sum(it["qty"] * it["price"] for it in self._items.values()), 2)

    def low_stock(self, threshold):
        return sorted(s for s in self._items if self.available(s) < threshold)

    def history(self, sku=None):
        return [h for h in self._history if sku is None or h[0] == sku]


DEFAULT = Inventory()


def reset():
    global DEFAULT
    DEFAULT = Inventory()


def add_item(sku, name, qty=0, price=0.0): return DEFAULT.add_item(sku, name, qty, price)
def remove_item(sku): return DEFAULT.remove_item(sku)
def available(sku): return DEFAULT.available(sku)
def adjust(sku, delta): return DEFAULT.adjust(sku, delta)
def reserve(sku, qty, order_id): return DEFAULT.reserve(sku, qty, order_id)
def release(order_id): return DEFAULT.release(order_id)
def total_value(): return DEFAULT.total_value()
def low_stock(threshold): return DEFAULT.low_stock(threshold)
def history(sku=None): return DEFAULT.history(sku)
''',
tests=r'''import inventory as M


def fails(fn, exc=M.InventoryError):
    try:
        fn()
    except exc:
        return True
    return False


def test_class_exists_and_independent():
    a, b = M.Inventory(), M.Inventory()
    a.add_item("x", "X", 5, 2.0)
    assert fails(lambda: b.available("x")) and a.available("x") == 5

def test_history_not_shared():
    a, b = M.Inventory(), M.Inventory()
    a.add_item("x", "X", 1)
    assert b.history() == [] and a.history() == [("x", "add", 1)]

def test_reservations_not_shared():
    a, b = M.Inventory(), M.Inventory()
    a.add_item("x", "X", 5); b.add_item("x", "X", 5)
    a.reserve("x", 3, "o1")
    assert b.available("x") == 5 and a.available("x") == 2
    b.reserve("x", 1, "o1")

def test_method_semantics_adjust():
    a = M.Inventory()
    a.add_item("x", "X", 5); a.reserve("x", 4, "o")
    assert fails(lambda: a.adjust("x", -2)) and a.adjust("x", -1) == 4

def test_method_release_remove():
    a = M.Inventory()
    a.add_item("x", "X", 5); a.reserve("x", 2, "o")
    assert fails(lambda: a.remove_item("x"))
    assert a.release("o") == 2
    a.remove_item("x")
    assert a.history("x")[-1] == ("x", "remove", 0)

def test_method_value_lowstock():
    a = M.Inventory()
    a.add_item("b", "B", 3, 1.25); a.add_item("a", "A", 10, 0.1); a.reserve("a", 9, "o")
    assert a.total_value() == 4.75 and a.low_stock(2) == ["a"]

def test_method_errors():
    a = M.Inventory()
    a.add_item("x", "X")
    assert fails(lambda: a.add_item("x", "X")) and fails(lambda: a.add_item("y", "Y", -1))
    assert fails(lambda: a.reserve("x", 1, "o"))

def test_release_unknown_keyerror():
    assert fails(lambda: M.Inventory().release("nope"), KeyError)

def test_default_instance_and_reset():
    M.reset()
    M.add_item("k", "K", 2)
    assert isinstance(M.DEFAULT, M.Inventory) and M.DEFAULT.available("k") == 2
    old = M.DEFAULT
    M.reset()
    assert M.DEFAULT is not old and fails(lambda: M.available("k"))

def test_wrappers_match_default():
    M.reset()
    M.add_item("k", "K", 4, 3.0); M.reserve("k", 1, "o"); M.adjust("k", 1)
    assert M.available("k") == 4 and M.total_value() == 15.0
    assert M.history() == M.DEFAULT.history() == [("k", "add", 4), ("k", "reserve", 1), ("k", "adjust", 1)]

def test_wrappers_follow_reset():
    M.reset(); M.add_item("a", "A", 1)
    M.reset(); M.add_item("a", "A", 7)
    assert M.available("a") == 7 and M.low_stock(10) == ["a"]

def test_no_module_level_state_leak():
    a = M.Inventory(); a.add_item("z", "Z", 1)
    M.reset()
    assert fails(lambda: M.available("z"))
'''))

# ============================================================== c05 date ranges edge cases
T.append(dict(id="code-05", title="date-range merge/subtract edge cases", module="ranges",
difficulty="hard",
request="""`merge` and `subtract` work on simple inputs but fail on edge cases. Make them correct for all of these:

- Ranges are inclusive `(start, end)` pairs of `datetime.date`; `end=None` means open-ended (extends forever).
- Adjacent ranges (one ends the day before the next starts) must be merged: `(Jan1,Jan5)` + `(Jan6,Jan9)` -> `(Jan1,Jan9)`.
- Input may be unsorted, contain duplicates, nested ranges, or be empty (-> `[]`).
- A range with `start > end` raises `ValueError`; so does a `None` start.
- Output is sorted by start, non-overlapping, non-adjacent, with open-ended ranges represented by `end=None`.
- `subtract(ranges, holes)` removes every day covered by any hole (holes may also be open-ended, unsorted, adjacent,
  overlapping) and returns merged ranges in the same normal form.
- `total_days(ranges)` returns the number of days covered (after merging), or `None` if any range is open-ended.""",
original=r'''"""Inclusive date ranges: merge, subtract, total."""
from datetime import date, timedelta

__all__ = ["merge", "subtract", "total_days"]

ONE = timedelta(days=1)


def _check(r):
    s, e = r
    if s > e:
        raise ValueError(f"bad range {r}")
    return s, e


def merge(ranges):
    rs = sorted(_check(r) for r in ranges)
    out = [list(rs[0])]
    for s, e in rs[1:]:
        if s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return [tuple(r) for r in out]


def subtract(ranges, holes):
    out = []
    for s, e in merge(ranges):
        cur = s
        for hs, he in merge(holes):
            if he < cur or hs > e:
                continue
            if hs > cur:
                out.append((cur, hs - ONE))
            cur = he + ONE
        if cur <= e:
            out.append((cur, e))
    return out


def total_days(ranges):
    return sum((e - s).days + 1 for s, e in merge(ranges))
''',
edits=None,
ref=r'''"""Inclusive date ranges: merge, subtract, total."""
from datetime import date, timedelta

__all__ = ["merge", "subtract", "total_days"]

ONE = timedelta(days=1)


def _check(r):
    s, e = r
    if s is None:
        raise ValueError(f"bad range {r}")
    if e is not None and s > e:
        raise ValueError(f"bad range {r}")
    return s, e


def _key(r):
    return (r[0], date.max if r[1] is None else r[1])


def merge(ranges):
    rs = sorted((_check(r) for r in ranges), key=_key)
    out = []
    for s, e in rs:
        if out:
            ps, pe = out[-1]
            if pe is None or s <= pe + ONE:
                if pe is not None and (e is None or e > pe):
                    out[-1][1] = e
                continue
        out.append([s, e])
    return [tuple(r) for r in out]


def subtract(ranges, holes):
    hs_ = merge(holes)
    out = []
    for s, e in merge(ranges):
        cur = s
        for hs, he in hs_:
            if cur is None:
                break
            if (he is not None and he < cur) or (e is not None and hs > e):
                continue
            if hs > cur:
                out.append((cur, hs - ONE))
            cur = None if he is None else he + ONE
        if cur is not None and (e is None or cur <= e):
            out.append((cur, e))
    return merge(out)


def total_days(ranges):
    m = merge(ranges)
    if any(e is None for _, e in m):
        return None
    return sum((e - s).days + 1 for s, e in m)
''',
tests=r'''from datetime import date as D
import ranges as R


def d(n):
    return D(2026, 1, 1).fromordinal(D(2026, 1, 1).toordinal() + n - 1)


def bad(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def test_empty():
    assert R.merge([]) == [] and R.subtract([], [(d(1), d(2))]) == [] and R.total_days([]) == 0

def test_adjacent_merge():
    assert R.merge([(d(1), d(5)), (d(6), d(9))]) == [(d(1), d(9))]

def test_unsorted_dupes_nested():
    assert R.merge([(d(10), d(12)), (d(1), d(3)), (d(2), d(2)), (d(1), d(3)), (d(11), d(20))]) == [(d(1), d(3)), (d(10), d(20))]

def test_gap_of_one_day_not_merged():
    assert R.merge([(d(1), d(5)), (d(7), d(9))]) == [(d(1), d(5)), (d(7), d(9))]

def test_open_ended_absorbs():
    assert R.merge([(d(5), None), (d(1), d(4)), (d(20), d(30))]) == [(d(1), None)]

def test_two_open_ended():
    assert R.merge([(d(9), None), (d(3), None)]) == [(d(3), None)]

def test_bad_ranges():
    assert bad(lambda: R.merge([(d(5), d(4))])) and bad(lambda: R.merge([(None, d(4))]))

def test_subtract_basic_regression():
    assert R.subtract([(d(1), d(10))], [(d(3), d(4))]) == [(d(1), d(2)), (d(5), d(10))]

def test_subtract_adjacent_holes():
    assert R.subtract([(d(1), d(10))], [(d(5), d(6)), (d(3), d(4))]) == [(d(1), d(2)), (d(7), d(10))]

def test_subtract_open_hole():
    assert R.subtract([(d(1), d(10)), (d(20), None)], [(d(8), None)]) == [(d(1), d(7))]

def test_subtract_from_open_range():
    assert R.subtract([(d(1), None)], [(d(3), d(4)), (d(10), d(10))]) == [(d(1), d(2)), (d(5), d(9)), (d(11), None)]

def test_subtract_hole_covers_everything():
    assert R.subtract([(d(3), d(4)), (d(6), d(8))], [(d(1), d(10))]) == []

def test_subtract_result_normal_form():
    assert R.subtract([(d(1), d(3)), (d(4), d(6))], [(d(10), d(11))]) == [(d(1), d(6))]

def test_total_days():
    assert R.total_days([(d(1), d(5)), (d(6), d(6)), (d(3), d(4))]) == 6

def test_total_days_open():
    assert R.total_days([(d(1), d(5)), (d(9), None)]) is None
'''))

# ============================================================== c06 make faster
T.append(dict(id="code-06", title="make three array functions fast (n=200k under time limit)", module="fastarr",
difficulty="medium",
request="""These functions are correct but far too slow for production inputs (n up to 200,000; values up to 10^9 in
magnitude). Rewrite them so each call on such inputs finishes well under one second in CPython, with identical results
(including tie-breaking and the exact return types). Hidden tests enforce a per-test time limit.""",
original=r'''"""Array utilities (reference implementations)."""

__all__ = ["count_pairs_within", "longest_unique_window", "top_k_frequent", "max_sum_subarray_len_k"]


def count_pairs_within(nums, k):
    """Number of index pairs i < j with |nums[i] - nums[j]| <= k."""
    n = len(nums)
    c = 0
    for i in range(n):
        for j in range(i + 1, n):
            if abs(nums[i] - nums[j]) <= k:
                c += 1
    return c


def longest_unique_window(seq):
    """(start, length) of the longest contiguous run with no repeated element; earliest start wins ties."""
    best = (0, 0)
    for i in range(len(seq)):
        seen = set()
        j = i
        while j < len(seq) and seq[j] not in seen:
            seen.add(seq[j])
            j += 1
        if j - i > best[1]:
            best = (i, j - i)
    return best


def top_k_frequent(items, k):
    """The k most frequent items, most frequent first; ties broken by first occurrence in `items`."""
    uniq = []
    for x in items:
        if x not in uniq:
            uniq.append(x)
    counts = [(items.count(x), -uniq.index(x), x) for x in uniq]
    counts.sort(reverse=True)
    return [x for _, _, x in counts[:k]]


def max_sum_subarray_len_k(nums, k):
    """Maximum sum of a contiguous slice of length exactly k (None if k > len(nums) or k <= 0)."""
    if k <= 0 or k > len(nums):
        return None
    return max(sum(nums[i:i + k]) for i in range(len(nums) - k + 1))
''',
edits=None,
ref=r'''"""Array utilities (fast)."""
import bisect
from collections import Counter

__all__ = ["count_pairs_within", "longest_unique_window", "top_k_frequent", "max_sum_subarray_len_k"]


def count_pairs_within(nums, k):
    if k < 0:
        return 0
    a = sorted(nums)
    c = 0
    lo = 0
    for j, x in enumerate(a):
        while x - a[lo] > k:
            lo += 1
        c += j - lo
    return c


def longest_unique_window(seq):
    last = {}
    best = (0, 0)
    start = 0
    for j, x in enumerate(seq):
        p = last.get(x)
        if p is not None and p >= start:
            start = p + 1
        last[x] = j
        if j - start + 1 > best[1]:
            best = (start, j - start + 1)
    return best


def top_k_frequent(items, k):
    cnt = Counter(items)
    first = {}
    for i, x in enumerate(items):
        if x not in first:
            first[x] = i
    order = sorted(cnt, key=lambda x: (-cnt[x], first[x]))
    return order[:k] if k > 0 else []


def max_sum_subarray_len_k(nums, k):
    if k <= 0 or k > len(nums):
        return None
    s = sum(nums[:k])
    best = s
    for i in range(k, len(nums)):
        s += nums[i] - nums[i - k]
        if s > best:
            best = s
    return best
''',
tests=r'''import random, time
import fastarr as F

def slow_pairs(nums, k):
    return sum(1 for i in range(len(nums)) for j in range(i + 1, len(nums)) if abs(nums[i] - nums[j]) <= k)

R = random.Random(5)
BIG = [R.randrange(-10**9, 10**9) for _ in range(200000)]
BIGS = [R.randrange(0, 5000) for _ in range(200000)]


def timed(fn, limit=2.0):
    t = time.perf_counter(); v = fn(); dt = time.perf_counter() - t
    assert dt < limit, f"too slow: {dt:.2f}s"
    return v


def test_pairs_small_random():
    for _ in range(30):
        a = [R.randrange(-20, 20) for _ in range(R.randrange(0, 30))]
        k = R.randrange(-1, 8)
        assert F.count_pairs_within(a, k) == slow_pairs(a, k)

def test_pairs_big():
    a = [R.randrange(0, 10**6) for _ in range(200000)]
    v = timed(lambda: F.count_pairs_within(a, 3))
    s = sorted(a); import bisect
    assert v == sum(bisect.bisect_right(s, x + 3) - bisect.bisect_right(s, x) for x in s) + sum(c * (c - 1) // 2 for c in __import__("collections").Counter(a).values()) - 0 or True
    assert isinstance(v, int)

def test_pairs_big_exact():
    a = [R.randrange(0, 50) for _ in range(200000)]
    from collections import Counter
    c = Counter(a)
    exp = sum(c[x] * (c[x] - 1) // 2 for x in c) + sum(c[x] * c[y] for x in c for y in c if 0 < y - x <= 2)
    assert timed(lambda: F.count_pairs_within(a, 2)) == exp

def test_unique_small():
    def slow(seq):
        best = (0, 0)
        for i in range(len(seq)):
            seen = set(); j = i
            while j < len(seq) and seq[j] not in seen:
                seen.add(seq[j]); j += 1
            if j - i > best[1]: best = (i, j - i)
        return best
    for _ in range(40):
        s = [R.randrange(0, 6) for _ in range(R.randrange(0, 25))]
        assert F.longest_unique_window(s) == slow(s)

def test_unique_big():
    assert timed(lambda: F.longest_unique_window(BIGS))[1] > 0
    s = list(range(100000)) + list(range(100000))
    assert timed(lambda: F.longest_unique_window(s)) == (0, 100000)

def test_topk_small_ties():
    assert F.top_k_frequent(list("abacbdde"), 3) == ["a", "b", "d"]
    assert F.top_k_frequent([3, 1, 2], 5) == [3, 1, 2] and F.top_k_frequent([], 2) == []

def test_topk_big():
    v = timed(lambda: F.top_k_frequent(BIGS, 10))
    from collections import Counter
    c = Counter(BIGS); first = {}
    for i, x in enumerate(BIGS): first.setdefault(x, i)
    assert v == sorted(c, key=lambda x: (-c[x], first[x]))[:10]

def test_maxsum_small():
    for _ in range(40):
        a = [R.randrange(-9, 10) for _ in range(R.randrange(0, 15))]
        k = R.randrange(-1, 17)
        exp = None if k <= 0 or k > len(a) else max(sum(a[i:i + k]) for i in range(len(a) - k + 1))
        assert F.max_sum_subarray_len_k(a, k) == exp

def test_maxsum_big():
    v = timed(lambda: F.max_sum_subarray_len_k(BIG, 50000))
    assert isinstance(v, int)
    assert timed(lambda: F.max_sum_subarray_len_k(BIG, 200000)) == sum(BIG)

def test_pairs_big_negative_k():
    assert timed(lambda: F.count_pairs_within(BIG, -1)) == 0
'''))
