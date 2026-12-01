

```python
"""A simple text buffer with a cursor."""

__all__ = ["TextBuffer"]


class TextBuffer:
    def __init__(self, text=""):
        self.text = text
        self.cursor = len(text)
        self._undo_stack = []
        self._redo_stack = []
        self._pending_group = False
        self._group_depth = 0

    def _push_state(self):
        self._undo_stack.append((self.text, self.cursor))
        self._redo_stack.clear()

    def move(self, pos):
        if not 0 <= pos <= len(self.text):
            raise IndexError(pos)
        self.cursor = pos
        self._pending_group = False

    def insert(self, s):
        """Insert s at the cursor; cursor moves to the end of the inserted text."""
        if not s:
            return
        if self._group_depth == 0:
            if len(s) == 1 and self._pending_group:
                pass
            else:
                self._push_state()
                self._pending_group = (len(s) == 1)
        c = self.cursor
        self.text = self.text[:c] + s + self.text[c:]
        self.cursor = c + len(s)
        if s in (" ", "\n"):
            self._pending_group = False

    def delete(self, n=1):
        """Backspace n characters before the cursor (fewer if at start). Returns deleted text."""
        c = self.cursor
        n = min(n, c)
        if n <= 0:
            return ""
        if self._group_depth == 0:
            self._push_state()
            self._pending_group = False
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
            if self._group_depth == 0:
                self._push_state()
                self._pending_group = False
            self.text = self.text.replace(old, new)
            self.cursor = len(self.text)
        return count

    def begin_group(self):
        """Start an explicit undo group. Nesting allowed; only outermost end closes."""
        if self._group_depth == 0:
            self._push_state()
            self._pending_group = False
        self._group_depth += 1

    def end_group(self):
        """End the innermost explicit undo group."""
        if self._group_depth > 0:
            self._group_depth -= 1

    def undo(self):
        """Revert the most recent edit group. Returns True if undone, False if nothing to undo."""
        if not self._undo_stack:
            return False
        self._redo_stack.append((self.text, self.cursor))
        self.text, self.cursor = self._undo_stack.pop()
        self._pending_group = False
        return True

    def redo(self):
        """Re-apply the most recently undone group. Returns True if redone, False if nothing."""
        if not self._redo_stack:
            return False
        self._undo_stack.append((self.text, self.cursor))
        self.text, self.cursor = self._redo_stack.pop()
        self._pending_group = False
        return True
```