<think>Working... {"decoy": 1}</think>
Here is the file:

```python
"""A simple text buffer with a cursor and undo/redo."""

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
```
