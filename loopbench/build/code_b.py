"""Code-change tasks c07-c12."""

T = []

# ============================================================== c07 recursion -> iteration
T.append(dict(id="code-07", title="port recursive tree walkers to iterative (deep inputs)", module="treewalk",
difficulty="medium",
request="""These walkers crash with RecursionError on deeply nested documents (nesting depth 100,000 occurs in
production). Port every function to an iterative implementation with exactly the same output, including ordering
(dict insertion order, list index order, pre-order) and path formatting. Do not change `sys.setrecursionlimit`.
`flatten` must also work when the top-level value is a scalar (returns `{"": value}`), and keys containing dots must
be kept verbatim.""",
original=r'''"""Walk nested dict/list documents."""

__all__ = ["flatten", "depth", "count_leaves", "find_paths", "unflatten_keys"]


def _join(prefix, key):
    return f"{prefix}.{key}" if prefix else str(key)


def flatten(doc, prefix=""):
    """Map dotted path -> leaf value. Lists use their index; empty containers are leaves."""
    if isinstance(doc, dict) and doc:
        out = {}
        for k, v in doc.items():
            out.update(flatten(v, _join(prefix, k)))
        return out
    if isinstance(doc, list) and doc:
        out = {}
        for i, v in enumerate(doc):
            out.update(flatten(v, _join(prefix, i)))
        return out
    return {prefix: doc}


def depth(doc):
    """Nesting depth: scalars and empty containers are 0, [1] is 1, [[1]] is 2."""
    if isinstance(doc, dict) and doc:
        return 1 + max(depth(v) for v in doc.values())
    if isinstance(doc, list) and doc:
        return 1 + max(depth(v) for v in doc)
    return 0


def count_leaves(doc):
    if isinstance(doc, dict) and doc:
        return sum(count_leaves(v) for v in doc.values())
    if isinstance(doc, list) and doc:
        return sum(count_leaves(v) for v in doc)
    return 1


def find_paths(doc, pred, prefix=""):
    """Pre-order list of paths of ALL nodes (containers and leaves) whose value satisfies pred."""
    out = []
    if pred(doc):
        out.append(prefix)
    if isinstance(doc, dict):
        for k, v in doc.items():
            out.extend(find_paths(v, pred, _join(prefix, k)))
    elif isinstance(doc, list):
        for i, v in enumerate(doc):
            out.extend(find_paths(v, pred, _join(prefix, i)))
    return out


def unflatten_keys(doc):
    """Return the set of top-level-to-leaf key paths as tuples (lists contribute ints)."""
    res = set()

    def rec(d, path):
        if isinstance(d, dict) and d:
            for k, v in d.items():
                rec(v, path + (k,))
        elif isinstance(d, list) and d:
            for i, v in enumerate(d):
                rec(v, path + (i,))
        else:
            res.add(path)
    rec(doc, ())
    return res
''',
edits=None,
ref=r'''"""Walk nested dict/list documents (iterative)."""

__all__ = ["flatten", "depth", "count_leaves", "find_paths", "unflatten_keys"]


def _join(prefix, key):
    return f"{prefix}.{key}" if prefix else str(key)


def _children(doc):
    if isinstance(doc, dict):
        return list(doc.items())
    if isinstance(doc, list):
        return list(enumerate(doc))
    return None


def flatten(doc, prefix=""):
    out = {}
    stack = [(doc, prefix)]
    while stack:
        d, p = stack.pop()
        ch = _children(d)
        if ch:
            for k, v in reversed(ch):
                stack.append((v, _join(p, k)))
        else:
            out[p] = d
    return out


def depth(doc):
    best = 0
    stack = [(doc, 0)]
    while stack:
        d, lvl = stack.pop()
        ch = _children(d)
        if ch:
            for _, v in ch:
                stack.append((v, lvl + 1))
        else:
            best = max(best, lvl)
    return best


def count_leaves(doc):
    n = 0
    stack = [doc]
    while stack:
        d = stack.pop()
        ch = _children(d)
        if ch:
            stack.extend(v for _, v in ch)
        else:
            n += 1
    return n


def find_paths(doc, pred, prefix=""):
    out = []
    stack = [(doc, prefix)]
    while stack:
        d, p = stack.pop()
        if pred(d):
            out.append(p)
        ch = _children(d)
        if ch:
            for k, v in reversed(ch):
                stack.append((v, _join(p, k)))
    return out


def unflatten_keys(doc):
    res = set()
    stack = [(doc, ())]
    while stack:
        d, path = stack.pop()
        ch = _children(d)
        if ch:
            for k, v in ch:
                stack.append((v, path + (k,)))
        else:
            res.add(path)
    return res
''',
tests=r'''import treewalk as W

DOC = {"a": {"b": 1, "c": [2, {"d": 3}, []]}, "e.f": {}, "g": [[], [4]], "h": None}


def deep(n, leaf=7):
    d = leaf
    for i in range(n):
        d = {"k": d} if i % 2 else [d]
    return d


def test_flatten_order():
    assert list(W.flatten(DOC).items()) == [("a.b", 1), ("a.c.0", 2), ("a.c.1.d", 3), ("a.c.2", []), ("e.f", {}),
                                            ("g.0", []), ("g.1.0", 4), ("h", None)]

def test_flatten_scalar():
    assert W.flatten(5) == {"": 5} and W.flatten({}) == {"": {}}

def test_depth_count_small():
    assert W.depth(DOC) == 4 and W.depth(3) == 0 and W.depth([1]) == 1 and W.count_leaves(DOC) == 8

def test_find_paths_preorder():
    assert W.find_paths(DOC, lambda v: isinstance(v, (list, dict))) == ["", "a", "a.c", "a.c.1", "a.c.2", "e.f", "g", "g.0", "g.1"]

def test_find_paths_leaves():
    assert W.find_paths(DOC, lambda v: isinstance(v, int)) == ["a.b", "a.c.0", "a.c.1.d", "g.1.0"]

def test_unflatten_small():
    assert W.unflatten_keys({"x": [1, {"y": 2}]}) == {("x", 0), ("x", 1, "y")}

def test_deep_flatten():
    f = W.flatten(deep(100000))
    assert len(f) == 1 and list(f.values()) == [7] and list(f)[0].count(".") == 99999

def test_deep_depth():
    assert W.depth(deep(100000)) == 100000

def test_deep_count():
    assert W.count_leaves(deep(100000)) == 1

def test_deep_find():
    p = W.find_paths(deep(100000), lambda v: v == 7)
    assert len(p) == 1 and p[0].endswith("0.k.0")

def test_deep_unflatten():
    (k,) = W.unflatten_keys(deep(100000))
    assert len(k) == 100000 and k[-1] == 0 and k[-2] == "k"

def test_wide_and_deep_mix():
    d = {"w": list(range(1000)), "d": deep(50000, leaf="z")}
    f = W.flatten(d)
    assert len(f) == 1001 and list(f)[0] == "w.0" and list(f.values())[-1] == "z"
'''))

# ============================================================== c08 CSV splitter bugs
T.append(dict(id="code-08", title="CSV-lite: quoting, escaped quotes, empty fields, header dedupe", module="csvlite",
difficulty="medium",
request='''Bug reports against `csvlite`:

1. `split_line('a,"b,c",d')` returns 4 fields; quoted fields may contain the delimiter.
2. Doubled quotes inside a quoted field mean one literal quote: `'"say ""hi""",x'` -> `['say "hi"', 'x']`.
3. Trailing empty fields are dropped: `'a,b,'` must give `['a', 'b', '']` and `''` must give `['']`.
4. Whitespace around a quoted field (`'a,  "b" ,c'`) must be ignored (field is `b`); whitespace in unquoted fields is
   kept as-is.
5. An unterminated quote, or text after a closing quote other than whitespace/delimiter, raises `CSVError`
   whose `.col` is the 0-based index (in the line) where the problem was detected: for an unterminated quote that
   is the index of the opening quote; for junk after a closing quote it is the index of the first junk character.
6. `read_records(lines)`: duplicate header names must be made unique by appending `_2`, `_3`, ... in order of
   appearance (`a,b,a,a` -> `a, b, a_2, a_3`), rows shorter than the header are padded with `None`, longer rows raise
   `CSVError`.

The `delim` parameter must keep working for all of this.''',
original=r'''"""Minimal CSV parsing."""

__all__ = ["CSVError", "split_line", "read_records"]


class CSVError(ValueError):
    def __init__(self, msg, col=None):
        super().__init__(msg)
        self.col = col


def split_line(line, delim=","):
    fields = []
    cur = ""
    in_q = False
    for ch in line:
        if ch == '"':
            in_q = not in_q
        elif ch == delim:
            fields.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        fields.append(cur)
    if in_q:
        raise CSVError("unterminated quote")
    return fields


def read_records(lines, delim=","):
    it = iter(lines)
    try:
        header = split_line(next(it).rstrip("\r\n"), delim)
    except StopIteration:
        return []
    out = []
    for line in it:
        line = line.rstrip("\r\n")
        if not line:
            continue
        row = split_line(line, delim)
        out.append(dict(zip(header, row)))
    return out
''',
edits=None,
ref=r'''"""Minimal CSV parsing."""

__all__ = ["CSVError", "split_line", "read_records"]


class CSVError(ValueError):
    def __init__(self, msg, col=None):
        super().__init__(msg)
        self.col = col


def split_line(line, delim=","):
    fields = []
    i, n = 0, len(line)
    while True:
        # start of field
        j = i
        while j < n and line[j] in " \t" and line[j] != delim:
            j += 1
        if j < n and line[j] == '"':
            start = j
            j += 1
            buf = []
            while True:
                if j >= n:
                    raise CSVError("unterminated quote", start)
                if line[j] == '"':
                    if j + 1 < n and line[j + 1] == '"':
                        buf.append('"')
                        j += 2
                        continue
                    j += 1
                    break
                buf.append(line[j])
                j += 1
            while j < n and line[j] in " \t" and line[j] != delim:
                j += 1
            if j < n and line[j] != delim:
                raise CSVError("text after closing quote", j)
            fields.append("".join(buf))
        else:
            k = line.find(delim, i)
            if k < 0:
                k = n
            fields.append(line[i:k])
            j = k
        if j >= n:
            return fields
        i = j + 1


def read_records(lines, delim=","):
    it = iter(lines)
    try:
        raw = split_line(next(it).rstrip("\r\n"), delim)
    except StopIteration:
        return []
    seen, header = {}, []
    for h in raw:
        seen[h] = seen.get(h, 0) + 1
        header.append(h if seen[h] == 1 else f"{h}_{seen[h]}")
    out = []
    for line in it:
        line = line.rstrip("\r\n")
        if not line:
            continue
        row = split_line(line, delim)
        if len(row) > len(header):
            raise CSVError("too many fields")
        row = row + [None] * (len(header) - len(row))
        out.append(dict(zip(header, row)))
    return out
''',
tests=r'''import csvlite as C


def err(line, delim=","):
    try:
        C.split_line(line, delim)
    except C.CSVError as e:
        return e
    raise AssertionError("no error")


def test_quoted_delim():
    assert C.split_line('a,"b,c",d') == ["a", "b,c", "d"]

def test_doubled_quotes():
    assert C.split_line('"say ""hi""",x') == ['say "hi"', "x"]

def test_trailing_empty():
    assert C.split_line("a,b,") == ["a", "b", ""] and C.split_line(",") == ["", ""]

def test_empty_line():
    assert C.split_line("") == [""]

def test_empty_quoted():
    assert C.split_line('"",a,""') == ["", "a", ""]

def test_ws_around_quoted():
    assert C.split_line('a,  "b" ,c') == ["a", "b", "c"]

def test_ws_unquoted_kept():
    assert C.split_line(" a , b") == [" a ", " b"]

def test_unterminated_col():
    assert err('x,"abc').col == 2

def test_junk_after_quote_col():
    assert err('"ab"c,d').col == 4

def test_other_delim():
    assert C.split_line('a;"b;c";', ";") == ["a", "b;c", ""]

def test_header_dedupe():
    r = C.read_records(["a,b,a,a", "1,2,3,4"])
    assert r == [{"a": "1", "b": "2", "a_2": "3", "a_3": "4"}]

def test_short_rows_padded():
    assert C.read_records(["x,y,z", "1", "", "1,2,3"]) == [{"x": "1", "y": None, "z": None}, {"x": "1", "y": "2", "z": "3"}]

def test_long_row_raises():
    try:
        C.read_records(["x", "1,2"])
        assert False
    except C.CSVError:
        pass

def test_empty_input():
    assert C.read_records([]) == []
'''))

# ============================================================== c09 undo/redo
T.append(dict(id="code-09", title="text buffer: add undo/redo with typing coalescing", module="textbuf",
difficulty="hard",
request="""Add undo/redo to `TextBuffer`:

- `undo()` reverts the most recent edit group and returns True (False if nothing to undo); `redo()` re-applies the most
  recently undone group (False if nothing). Any new edit after an undo clears the redo history.
- Cursor position is part of the state: after `undo()` the cursor is where it was before the undone group; after
  `redo()` it is where it was after that group.
- Coalescing: consecutive `insert()` calls each inserting a single non-whitespace... more precisely: consecutive
  single-character inserts where each one is typed exactly at the end of the previous one (cursor unchanged in
  between) form ONE group, until a character that is a space or newline is inserted (that character ends the group
  and belongs to it). Multi-character inserts, deletes, `move()` calls and `replace_all()` always end the current
  group; each delete/replace_all is its own group.
- `move()` alone is not undoable (it does not create a group) but it does break coalescing.
- `begin_group()` / `end_group()` let callers group arbitrary edits into one undo step (nesting allowed; only the
  outermost end closes the group). Edits inside an explicit group never coalesce with edits outside it.
- `undo()`/`redo()` themselves end any pending typing group.""",
original=r'''"""A simple text buffer with a cursor."""

__all__ = ["TextBuffer"]


class TextBuffer:
    def __init__(self, text=""):
        self.text = text
        self.cursor = len(text)

    def move(self, pos):
        if not 0 <= pos <= len(self.text):
            raise IndexError(pos)
        self.cursor = pos

    def insert(self, s):
        """Insert s at the cursor; cursor moves to the end of the inserted text."""
        if not s:
            return
        c = self.cursor
        self.text = self.text[:c] + s + self.text[c:]
        self.cursor = c + len(s)

    def delete(self, n=1):
        """Backspace n characters before the cursor (fewer if at start). Returns deleted text."""
        c = self.cursor
        n = min(n, c)
        if n <= 0:
            return ""
        gone = self.text[c - n:c]
        self.text = self.text[:c - n] + self.text[c:]
        self.cursor = c - n
        return gone

    def replace_all(self, old, new):
        """Replace every occurrence; cursor goes to the end of the text. Returns the count."""
        if not old:
            raise ValueError("empty pattern")
        count = self.text.count(old)
        if count:
            self.text = self.text.replace(old, new)
            self.cursor = len(self.text)
        return count
''',
edits=None,
ref=r'''"""A simple text buffer with a cursor and undo/redo."""

__all__ = ["TextBuffer"]


class TextBuffer:
    def __init__(self, text=""):
        self.text = text
        self.cursor = len(text)
        self._undo = []          # list of (before_state, after_state)
        self._redo = []
        self._typing = False     # an open coalescing typing group at top of _undo
        self._depth = 0
        self._group_before = None

    # -- state helpers
    def _state(self):
        return (self.text, self.cursor)

    def _set(self, st):
        self.text, self.cursor = st

    def _end_typing(self):
        self._typing = False

    def _record(self, before, coalesce=False, closes=False):
        self._redo.clear()
        if self._depth:
            return
        after = self._state()
        if coalesce and self._typing and self._undo and self._undo[-1][1][1] == before[1] and self._undo[-1][1] == before:
            self._undo[-1] = (self._undo[-1][0], after)
        else:
            self._undo.append((before, after))
        self._typing = coalesce and not closes

    def begin_group(self):
        if self._depth == 0:
            self._end_typing()
            self._group_before = self._state()
        self._depth += 1

    def end_group(self):
        if self._depth == 0:
            raise RuntimeError("end_group without begin_group")
        self._depth -= 1
        if self._depth == 0:
            if self._state() != self._group_before:
                self._undo.append((self._group_before, self._state()))
                self._redo.clear()
            self._typing = False

    def undo(self):
        self._end_typing()
        if not self._undo:
            return False
        before, after = self._undo.pop()
        self._set(before)
        self._redo.append((before, after))
        return True

    def redo(self):
        self._end_typing()
        if not self._redo:
            return False
        before, after = self._redo.pop()
        self._set(after)
        self._undo.append((before, after))
        return True

    def move(self, pos):
        if not 0 <= pos <= len(self.text):
            raise IndexError(pos)
        self.cursor = pos
        self._end_typing()

    def insert(self, s):
        if not s:
            return
        before = self._state()
        c = self.cursor
        self.text = self.text[:c] + s + self.text[c:]
        self.cursor = c + len(s)
        single = len(s) == 1
        self._record(before, coalesce=single, closes=s in (" ", "\n"))

    def delete(self, n=1):
        c = self.cursor
        n = min(n, c)
        self._end_typing()
        if n <= 0:
            return ""
        before = self._state()
        gone = self.text[c - n:c]
        self.text = self.text[:c - n] + self.text[c:]
        self.cursor = c - n
        self._record(before)
        self._typing = False
        return gone

    def replace_all(self, old, new):
        if not old:
            raise ValueError("empty pattern")
        self._end_typing()
        count = self.text.count(old)
        if count:
            before = self._state()
            self.text = self.text.replace(old, new)
            self.cursor = len(self.text)
            self._record(before)
            self._typing = False
        return count
''',
tests=r'''import textbuf as T


def typed(b, s):
    for ch in s:
        b.insert(ch)


def test_basic_undo_redo():
    b = T.TextBuffer("ab")
    b.insert("XYZ")
    assert b.undo() and (b.text, b.cursor) == ("ab", 2)
    assert b.redo() and (b.text, b.cursor) == ("abXYZ", 5)
    assert not b.redo()

def test_nothing_to_undo():
    assert T.TextBuffer("x").undo() is False

def test_typing_coalesces_until_space():
    b = T.TextBuffer()
    typed(b, "hello world")
    b.undo()
    assert b.text == "hello "
    b.undo()
    assert b.text == "" and not b.undo()

def test_newline_ends_group():
    b = T.TextBuffer()
    typed(b, "ab\ncd")
    b.undo(); assert b.text == "ab\n"
    b.undo(); assert b.text == ""

def test_move_breaks_coalescing_and_is_not_undoable():
    b = T.TextBuffer("--")
    typed(b, "ab"); b.move(0); typed(b, "cd")
    assert b.text == "cd--ab"
    b.undo(); assert (b.text, b.cursor) == ("--ab", 0)
    b.undo(); assert (b.text, b.cursor) == ("--", 2)

def test_multichar_insert_own_group():
    b = T.TextBuffer()
    typed(b, "ab"); b.insert("CD"); typed(b, "e")
    b.undo(); assert b.text == "abCD"
    b.undo(); assert b.text == "ab"

def test_delete_groups():
    b = T.TextBuffer("hello")
    b.delete(); b.delete(2)
    assert b.text == "he"
    b.undo(); assert (b.text, b.cursor) == ("hell", 4)
    b.undo(); assert (b.text, b.cursor) == ("hello", 5)

def test_new_edit_clears_redo():
    b = T.TextBuffer()
    b.insert("abc"); b.undo(); b.insert("z")
    assert not b.redo() and b.text == "z"

def test_replace_all_undo():
    b = T.TextBuffer("a-b-c")
    b.move(1)
    assert b.replace_all("-", "+") == 2
    b.undo()
    assert (b.text, b.cursor) == ("a-b-c", 1)

def test_explicit_group_nested():
    b = T.TextBuffer("x")
    b.begin_group(); b.insert("1"); b.begin_group(); b.delete(); b.insert("23"); b.end_group(); typed(b, "4"); b.end_group()
    assert b.text == "x234"
    b.undo(); assert (b.text, b.cursor) == ("x", 1)
    b.redo(); assert (b.text, b.cursor) == ("x234", 4)

def test_group_does_not_coalesce_with_outside():
    b = T.TextBuffer()
    typed(b, "ab"); b.begin_group(); typed(b, "cd"); b.end_group(); typed(b, "ef")
    b.undo(); assert b.text == "abcd"
    b.undo(); assert b.text == "ab"

def test_undo_ends_typing_group():
    b = T.TextBuffer()
    typed(b, "ab"); b.undo(); typed(b, "cd"); b.undo()
    assert b.text == "" and b.redo() and b.text == "cd"

def test_multi_redo_chain():
    b = T.TextBuffer()
    b.insert("A"); b.insert(" "); b.insert("BB"); b.delete()
    while b.undo():
        pass
    assert b.text == ""
    seq = []
    while b.redo():
        seq.append(b.text)
    assert seq == ["A ", "A BB", "A B"]
'''))

# ============================================================== c10 token bucket bugs
T.append(dict(id="code-10", title="token-bucket rate limiter: refill math and retry_after", module="ratelimit",
difficulty="medium",
request="""The rate limiter has several bugs (hidden tests use a fake clock):

- Refill must be continuous: tokens accrue at `rate` tokens per second as a float, never lost to rounding, and never
  exceed `burst`.
- `acquire(n)` either takes `n` tokens and returns True, or takes nothing and returns False. `n` larger than `burst`
  raises ValueError; `n <= 0` raises ValueError.
- `retry_after(n)` returns the number of seconds until `n` tokens will be available (0.0 if available now), without
  consuming anything.
- If the clock goes backwards, treat elapsed time as 0 (do not remove tokens), and continue from the new time.
- A new limiter starts full.
- `KeyedLimiter` keeps an independent bucket per key, created lazily with the same rate/burst, and `prune(idle)` drops
  buckets that are full and have not been touched for at least `idle` seconds, returning how many were dropped.""",
original=r'''"""Token bucket rate limiting."""
import time

__all__ = ["TokenBucket", "KeyedLimiter"]


class TokenBucket:
    def __init__(self, rate, burst, clock=time.monotonic):
        if rate <= 0 or burst <= 0:
            raise ValueError("rate and burst must be positive")
        self.rate = rate
        self.burst = burst
        self.clock = clock
        self.tokens = 0
        self.last = clock()

    def _refill(self):
        now = self.clock()
        elapsed = now - self.last
        self.tokens += int(elapsed * self.rate)
        self.last = now

    def acquire(self, n=1):
        self._refill()
        if self.tokens >= n:
            self.tokens -= n
            return True
        return False

    def retry_after(self, n=1):
        self._refill()
        return (n - self.tokens) / self.rate


class KeyedLimiter:
    def __init__(self, rate, burst, clock=time.monotonic):
        self.rate, self.burst, self.clock = rate, burst, clock
        self.buckets = {}

    def acquire(self, key, n=1):
        b = self.buckets.setdefault(key, TokenBucket(self.rate, self.burst, self.clock))
        return b.acquire(n)

    def prune(self, idle):
        dropped = 0
        for k in list(self.buckets):
            if self.clock() - self.buckets[k].last > idle:
                del self.buckets[k]
                dropped += 1
        return dropped
''',
edits=None,
ref=r'''"""Token bucket rate limiting."""
import time

__all__ = ["TokenBucket", "KeyedLimiter"]


class TokenBucket:
    def __init__(self, rate, burst, clock=time.monotonic):
        if rate <= 0 or burst <= 0:
            raise ValueError("rate and burst must be positive")
        self.rate = rate
        self.burst = burst
        self.clock = clock
        self.tokens = float(burst)
        self.last = clock()
        self.touched = self.last

    def _refill(self):
        now = self.clock()
        elapsed = max(0.0, now - self.last)
        self.tokens = min(float(self.burst), self.tokens + elapsed * self.rate)
        self.last = now

    def _check(self, n):
        if n <= 0 or n > self.burst:
            raise ValueError("bad n")

    def acquire(self, n=1):
        self._check(n)
        self._refill()
        self.touched = self.last
        if self.tokens >= n:
            self.tokens -= n
            return True
        return False

    def retry_after(self, n=1):
        self._check(n)
        self._refill()
        if self.tokens >= n:
            return 0.0
        return (n - self.tokens) / self.rate


class KeyedLimiter:
    def __init__(self, rate, burst, clock=time.monotonic):
        self.rate, self.burst, self.clock = rate, burst, clock
        self.buckets = {}

    def acquire(self, key, n=1):
        b = self.buckets.get(key)
        if b is None:
            b = self.buckets[key] = TokenBucket(self.rate, self.burst, self.clock)
        return b.acquire(n)

    def prune(self, idle):
        dropped = 0
        now = self.clock()
        for k in list(self.buckets):
            b = self.buckets[k]
            b._refill()
            if b.tokens >= b.burst and now - b.touched >= idle:
                del self.buckets[k]
                dropped += 1
        return dropped
''',
tests=r'''import ratelimit as L


class Clock:
    def __init__(self): self.t = 50.0
    def __call__(self): return self.t


def bucket(rate=2.0, burst=5):
    c = Clock()
    return L.TokenBucket(rate, burst, c), c


def test_starts_full():
    b, _ = bucket()
    assert all(b.acquire() for _ in range(5)) and not b.acquire()

def test_fractional_refill_accumulates():
    b, c = bucket(rate=1.0, burst=3)
    for _ in range(3): b.acquire()
    for _ in range(4):
        c.t += 0.25
        b.retry_after(1)
    assert b.acquire() and not b.acquire()

def test_refill_capped_at_burst():
    b, c = bucket(rate=10.0, burst=4)
    c.t += 100
    assert b.acquire(4) and not b.acquire(1)

def test_all_or_nothing():
    b, c = bucket(rate=1.0, burst=5)
    b.acquire(4)
    assert not b.acquire(2) and b.acquire(1)

def test_bad_n():
    b, _ = bucket(burst=5)
    for n in (0, -1, 6):
        try:
            b.acquire(n); assert False
        except ValueError:
            pass

def test_retry_after_values():
    b, c = bucket(rate=2.0, burst=5)
    assert b.retry_after(5) == 0.0
    b.acquire(5)
    assert abs(b.retry_after(1) - 0.5) < 1e-9 and abs(b.retry_after(3) - 1.5) < 1e-9
    c.t += 0.5
    assert abs(b.retry_after(3) - 1.0) < 1e-9 and b.acquire(1)

def test_retry_after_does_not_consume():
    b, _ = bucket()
    b.retry_after(5); b.retry_after(5)
    assert b.acquire(5)

def test_clock_backwards():
    b, c = bucket(rate=1.0, burst=5)
    b.acquire(5); c.t -= 10
    assert not b.acquire()
    c.t += 1.0
    assert b.acquire() and not b.acquire()

def test_keyed_independent():
    c = Clock()
    k = L.KeyedLimiter(1.0, 2, c)
    assert k.acquire("a") and k.acquire("a") and not k.acquire("a") and k.acquire("b")

def test_keyed_prune():
    c = Clock()
    k = L.KeyedLimiter(1.0, 2, c)
    k.acquire("a")
    c.t = 51.0; k.acquire("b", 2)
    c.t = 51.5; k.acquire("c")
    c.t = 53.0
    assert k.prune(2.5) == 1 and set(k.buckets) == {"b", "c"}
    k.acquire("e", 2)
    c.t = 54.0
    assert k.prune(1.0) == 2 and set(k.buckets) == {"e"}
'''))

# ============================================================== c11 semver
T.append(dict(id="code-11", title="semver: full precedence rules + range matching", module="semver",
difficulty="hard",
request="""Bring this module up to Semantic Versioning 2.0 and add range matching:

- `parse` must accept prerelease (`1.2.3-alpha.1`) and build metadata (`1.2.3+build.5`, `1.2.3-rc.1+exp`) and reject
  leading zeros in numeric identifiers (`01.2.3`, `1.2.3-alpha.01`) and empty identifiers, raising ValueError.
- Ordering (`<`, `==`, sorting) must follow SemVer precedence: prerelease < release; prerelease identifiers compared
  left to right, numeric ones numerically and lower than alphanumeric ones (ASCII order), a longer list wins when all
  preceding are equal; build metadata is ignored for precedence and equality (but kept by `str()`).
- Add `satisfies(version_str, range_str) -> bool`. A range is a space-separated AND of comparators, and `||` separates
  OR alternatives. Comparators: `=V`, `V` (same as `=`), `>V`, `>=V`, `<V`, `<=V`, `^V` and `~V`.
  `^1.2.3` means `>=1.2.3 <2.0.0`; `^0.2.3` means `>=0.2.3 <0.3.0`; `^0.0.3` means `>=0.0.3 <0.0.4`.
  `~1.2.3` means `>=1.2.3 <1.3.0`. A prerelease version only satisfies a range if some comparator in the same
  AND-set names a version with the same major.minor.patch that also has a prerelease (npm rule); otherwise it is
  excluded even if it is numerically within bounds.""",
original=r'''"""Semantic version parsing and comparison."""
import functools
import re

__all__ = ["Version", "parse"]

_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch):
        self.major, self.minor, self.patch = major, minor, patch

    def _key(self):
        return (self.major, self.minor, self.patch)

    def __eq__(self, other):
        return self._key() == other._key()

    def __lt__(self, other):
        return self._key() < other._key()

    def __hash__(self):
        return hash(self._key())

    def __str__(self):
        return f"{self.major}.{self.minor}.{self.patch}"

    def __repr__(self):
        return f"Version({str(self)!r})"

    def bump(self, part):
        if part == "major":
            return Version(self.major + 1, 0, 0)
        if part == "minor":
            return Version(self.major, self.minor + 1, 0)
        if part == "patch":
            return Version(self.major, self.minor, self.patch + 1)
        raise ValueError(part)


def parse(s):
    m = _RE.match(s.strip())
    if not m:
        raise ValueError(f"invalid version {s!r}")
    return Version(*map(int, m.groups()))
''',
edits=None,
ref=r'''"""Semantic version parsing and comparison (SemVer 2.0) + ranges."""
import functools
import re

__all__ = ["Version", "parse", "satisfies"]

_NUM = r"(0|[1-9]\d*)"
_ID = r"(?:0|[1-9]\d*|\d*[A-Za-z-][0-9A-Za-z-]*)"
_RE = re.compile(rf"^{_NUM}\.{_NUM}\.{_NUM}(?:-({_ID}(?:\.{_ID})*))?(?:\+([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$")


@functools.total_ordering
class Version:
    def __init__(self, major, minor, patch, pre=(), build=()):
        self.major, self.minor, self.patch = major, minor, patch
        self.pre, self.build = tuple(pre), tuple(build)

    def _key(self):
        if not self.pre:
            pk = (1,)
        else:
            pk = (0,) + tuple((0, int(p), "") if p.isdigit() else (1, 0, p) for p in self.pre)
        return (self.major, self.minor, self.patch, pk)

    def __eq__(self, other):
        return self._key() == other._key()

    def __lt__(self, other):
        a, b = self._key(), other._key()
        if a[:3] != b[:3]:
            return a[:3] < b[:3]
        pa, pb = a[3], b[3]
        if pa[0] != pb[0]:
            return pa[0] < pb[0]
        return pa[1:] < pb[1:]

    def __hash__(self):
        return hash(self._key())

    def __str__(self):
        s = f"{self.major}.{self.minor}.{self.patch}"
        if self.pre:
            s += "-" + ".".join(self.pre)
        if self.build:
            s += "+" + ".".join(self.build)
        return s

    def __repr__(self):
        return f"Version({str(self)!r})"

    def bump(self, part):
        if part == "major":
            return Version(self.major + 1, 0, 0)
        if part == "minor":
            return Version(self.major, self.minor + 1, 0)
        if part == "patch":
            return Version(self.major, self.minor, self.patch + 1)
        raise ValueError(part)


def parse(s):
    m = _RE.match(s.strip())
    if not m:
        raise ValueError(f"invalid version {s!r}")
    a, b, c, pre, build = m.groups()
    return Version(int(a), int(b), int(c), pre.split(".") if pre else (), build.split(".") if build else ())


def _comparators(tok):
    for op in (">=", "<=", ">", "<", "=", "^", "~"):
        if tok.startswith(op):
            v = parse(tok[len(op):])
            break
    else:
        op, v = "=", parse(tok)
    if op == "^":
        if v.major:
            hi = Version(v.major + 1, 0, 0, ("0",))
        elif v.minor:
            hi = Version(0, v.minor + 1, 0, ("0",))
        else:
            hi = Version(0, 0, v.patch + 1, ("0",))
        return [(">=", v), ("<", hi)], v
    if op == "~":
        return [(">=", v), ("<", Version(v.major, v.minor + 1, 0, ("0",)))], v
    return [(op, v)], v


def _test(op, a, b):
    return {"=": a == b, ">": a > b, ">=": a >= b, "<": a < b, "<=": a <= b}[op]


def satisfies(version, rng):
    v = parse(version)
    for alt in rng.split("||"):
        toks = alt.split()
        if not toks:
            continue
        comps, named = [], []
        for t in toks:
            c, base = _comparators(t)
            comps.extend(c)
            named.append(base)
        if not all(_test(op, v, b) for op, b in comps):
            continue
        if v.pre and not any(n.pre and (n.major, n.minor, n.patch) == (v.major, v.minor, v.patch) for n in named):
            continue
        return True
    return False
''',
tests=r'''import semver as S


def bad(s):
    try:
        S.parse(s)
    except ValueError:
        return True
    return False


def test_parse_pre_build():
    v = S.parse("1.2.3-rc.1+exp.sha")
    assert str(v) == "1.2.3-rc.1+exp.sha"

def test_reject_leading_zeros_and_empty():
    assert bad("01.2.3") and bad("1.2.3-alpha.01") and bad("1.2.3-") and bad("1.2.3-a..b") and bad("1.2.3+")

def test_accept_zero_and_hyphen_ids():
    assert str(S.parse("0.0.0-0.x-y.0a")) == "0.0.0-0.x-y.0a"

def test_spec_ordering():
    seq = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2", "1.0.0-beta.11",
           "1.0.0-rc.1", "1.0.0"]
    vs = [S.parse(x) for x in seq]
    assert all(a < b for a, b in zip(vs, vs[1:]))
    assert sorted(reversed(vs)) == vs

def test_build_ignored():
    assert S.parse("1.0.0+a") == S.parse("1.0.0+b") and hash(S.parse("1.0.0+a")) == hash(S.parse("1.0.0"))

def test_regression_basic_compare():
    assert S.parse("1.10.0") > S.parse("1.9.9") and S.parse("2.0.0").bump("minor") == S.parse("2.1.0")

def test_simple_comparators():
    assert S.satisfies("1.2.3", ">=1.2.0 <1.3.0") and not S.satisfies("1.3.0", ">=1.2.0 <1.3.0")
    assert S.satisfies("1.2.3", "1.2.3") and S.satisfies("1.2.3", "=1.2.3") and not S.satisfies("1.2.4", "<=1.2.3")

def test_or():
    assert S.satisfies("3.0.0", "<2.0.0 || >=3.0.0") and not S.satisfies("2.5.0", "<2.0.0 || >=3.0.0")

def test_caret():
    assert S.satisfies("1.9.9", "^1.2.3") and not S.satisfies("2.0.0", "^1.2.3") and not S.satisfies("1.2.2", "^1.2.3")

def test_caret_zero():
    assert S.satisfies("0.2.9", "^0.2.3") and not S.satisfies("0.3.0", "^0.2.3")
    assert S.satisfies("0.0.3", "^0.0.3") and not S.satisfies("0.0.4", "^0.0.3")

def test_tilde():
    assert S.satisfies("1.2.9", "~1.2.3") and not S.satisfies("1.3.0", "~1.2.3")

def test_prerelease_excluded():
    assert not S.satisfies("1.5.0-beta", ">=1.0.0 <2.0.0") and not S.satisfies("2.0.0-rc.1", "^1.2.3")

def test_prerelease_included_same_tuple():
    assert S.satisfies("1.2.3-beta.4", ">=1.2.3-beta.2 <1.3.0") and not S.satisfies("1.2.4-beta.4", ">=1.2.3-beta.2 <1.3.0")

def test_prerelease_below_bound():
    assert not S.satisfies("1.2.3-alpha", ">=1.2.3-beta.2")

def test_prerelease_caret():
    assert S.satisfies("1.2.3-rc.2", "^1.2.3-rc.1") and S.satisfies("1.4.0", "^1.2.3-rc.1")
'''))

# ============================================================== c12 money allocation
T.append(dict(id="code-12", title="money allocation: exact sums, negatives, zero weights", module="money",
difficulty="medium",
request="""`allocate` and `split_even` lose or invent cents. Make them exact:

- `allocate(amount, weights)` splits an integer number of cents proportionally to non-negative weights (ints or floats)
  so the parts sum EXACTLY to `amount`. Use the largest-remainder method: every part gets the floor of its exact share
  (computed exactly, no float error for int weights - use fractions), then leftover cents go one each to the parts
  with the largest fractional remainders; ties go to the lower index.
- Negative amounts: allocate the absolute value, then negate every part (so `allocate(-5, [1,1])` is `[-3, -2]`).
- Zero weights get 0. If all weights are zero (or the list is empty) raise ValueError; negative weights raise ValueError.
- `split_even(amount, n)` is `allocate(amount, [1]*n)`; `n <= 0` raises ValueError.
- `format_cents(c)` formats with thousands separators and sign: `-123456` -> `"-$1,234.56"`, `5` -> `"$0.05"`.""",
original=r'''"""Money helpers working in integer cents."""

__all__ = ["allocate", "split_even", "format_cents"]


def allocate(amount, weights):
    total = sum(weights)
    if total == 0:
        raise ValueError("weights sum to zero")
    return [round(amount * w / total) for w in weights]


def split_even(amount, n):
    return allocate(amount, [1] * n)


def format_cents(c):
    return f"${c / 100:.2f}"
''',
edits=None,
ref=r'''"""Money helpers working in integer cents."""
from fractions import Fraction

__all__ = ["allocate", "split_even", "format_cents"]


def allocate(amount, weights):
    weights = list(weights)
    if any(w < 0 for w in weights):
        raise ValueError("negative weight")
    ws = [Fraction(w) for w in weights]
    total = sum(ws)
    if not ws or total == 0:
        raise ValueError("weights sum to zero")
    sign = -1 if amount < 0 else 1
    a = abs(amount)
    exact = [a * w / total for w in ws]
    parts = [int(e) for e in exact]
    left = a - sum(parts)
    order = sorted(range(len(ws)), key=lambda i: (-(exact[i] - parts[i]), i))
    for i in order[:left]:
        parts[i] += 1
    return [sign * p for p in parts]


def split_even(amount, n):
    if n <= 0:
        raise ValueError("n must be positive")
    return allocate(amount, [1] * n)


def format_cents(c):
    sign = "-" if c < 0 else ""
    c = abs(c)
    return f"{sign}${c // 100:,}.{c % 100:02d}"
''',
tests=r'''import money as M


def bad(fn):
    try:
        fn()
    except ValueError:
        return True
    return False


def test_sum_exact_thirds():
    assert M.allocate(100, [1, 1, 1]) == [34, 33, 33]

def test_largest_remainder():
    assert M.allocate(10, [1, 2, 3, 4]) == [1, 2, 3, 4] and M.allocate(7, [5, 3, 2]) == [4, 2, 1]

def test_ties_lower_index():
    assert M.allocate(2, [1, 1, 1]) == [1, 1, 0]

def test_float_weights():
    r = M.allocate(1000, [0.1, 0.2, 0.7])
    assert r == [100, 200, 700]

def test_negative_amount():
    assert M.allocate(-5, [1, 1]) == [-3, -2] and sum(M.allocate(-101, [3, 3, 1])) == -101

def test_zero_weights():
    assert M.allocate(9, [0, 1, 0, 2]) == [0, 3, 0, 6]

def test_errors():
    assert bad(lambda: M.allocate(5, [0, 0])) and bad(lambda: M.allocate(5, [])) and bad(lambda: M.allocate(5, [1, -1]))

def test_big_exact():
    w = [3, 7, 11, 13, 17]
    for amt in (0, 1, 999_999_999_999, 12345):
        r = M.allocate(amt, w)
        assert sum(r) == amt and all(abs(p - amt * x / 51) < 1 for p, x in zip(r, w))

def test_split_even():
    assert M.split_even(10, 3) == [4, 3, 3] and bad(lambda: M.split_even(10, 0))

def test_format():
    assert M.format_cents(-123456) == "-$1,234.56" and M.format_cents(5) == "$0.05" and M.format_cents(100000000) == "$1,000,000.00"
'''))
