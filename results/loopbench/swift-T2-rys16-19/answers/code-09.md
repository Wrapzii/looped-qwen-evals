

```python
"""A simple text buffer with a cursor."""

__all__ = ["TextBuffer"]


class TextBuffer:
    def __init__(self, text=""):
        self.text = text
        self.cursor = len(text)
        self._undo_stack = []
        self._redo_stack = []
        self._typing_group = False
        self._group_depth = 0

    def move(self, pos):
        if not 0 <= pos <= len(self.text):
            raise IndexError(pos)
        self._typing_group = False
        self.cursor = pos

    def insert(self, s):
        """Insert s at the cursor; cursor moves to the end of the inserted text."""
        if not s:
            return
        c = self.cursor

        if len(s) == 1 and self._typing_group and self._group_depth == 0:
            # Continue the current typing group
            self.text = self.text[:c] + s + self.text[c:]
            self.cursor = c + 1
            if s == ' ' or s == '\n':
                self._typing_group = False
        else:
            # Start a new group
            self._start_group()
            self.text = self.text[:c] + s + self.text[c:]
            self.cursor = c + len(s)
            if len(s) == 1 and s not in (' ', '\n') and self._group_depth == 0:
                self._typing_group = True
            else:
                self._typing_group = False

    def delete(self, n=1):
        """Backspace n characters before the cursor (fewer if at start). Returns deleted text."""
        c = self.cursor
        n = min(n, c)
        if n <= 0:
            return ""
        self._start_group()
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
            self._start_group()
            self.text = self.text.replace(old, new)
            self.cursor = len(self.text)
        return count

    def begin_group(self):
        """Begin an explicit group. Nesting allowed; only the outermost end closes it."""
        self._typing_group = False
        self._group_depth += 1
        if self._group_depth == 1:
            self._undo_stack.append((self.text, self.cursor))
            self._redo_stack.clear()

    def end_group(self):
        """End an explicit group. Only the outermost end closes the group."""
        if self._group_depth > 0:
            self._group_depth -= 1

    def undo(self):
        """Revert the most recent edit group. Returns True if undone, False if nothing to undo."""
        self._typing_group = False
        if not self._undo_stack:
            return False
        self._redo_stack.append((self.text, self.cursor))
        self.text, self.cursor = self._undo_stack.pop()
        return True

    def redo(self):
        """Re-apply the most recently undone group. Returns True if redone, False if nothing."""
        if not self._redo_stack:
            return False
        self._undo_stack.append((self.text, self.cursor))
        self.text, self.cursor = self._redo_stack.pop()
        return True

    def _start_group(self):
        """Start a new undo group for a non-typing edit (or typing outside explicit groups)."""
        self._typing_group = False
        if self._group_depth == 0:
            self._undo_stack.append((self.text, self.cursor))
            self._redo_stack.clear()
```