

```python
"""A simple text buffer with a cursor."""

__all__ = ["TextBuffer"]


class TextBuffer:
    def __init__(self, text=""):
        self.text = text
        self.cursor = len(text)
        self._undo_stack = []
        self._redo_stack = []
        self._group_active = False
        self._pending_group = False
        self._group_depth = 0

    def _snapshot(self):
        return (self.text, self.cursor)

    def _start_group(self):
        self._undo_stack.append(self._snapshot())
        self._redo_stack.clear()
        self._group_active = True

    def move(self, pos):
        if not 0 <= pos <= len(self.text):
            raise IndexError(pos)
        # move() breaks coalescing but is not undoable
        self._pending_group = False
        self.cursor = pos

    def insert(self, s):
        """Insert s at the cursor; cursor moves to the end of the inserted text."""
        if not s:
            return
        c = self.cursor

        if self._group_depth > 0:
            # Inside an explicit group: no coalescing, no new pushes
            pass
        elif not self._group_active:
            self._start_group()
            if len(s) == 1 and c == len(self.text) and s not in (' ', '\n'):
                self._pending_group = True
            else:
                self._pending_group = False
        elif self._pending_group and len(s) == 1 and c == len(self.text):
            # Continue the current coalescing typing group
            pass
        else:
            # Start a new group
            self._start_group()
            if len(s) == 1 and c == len(self.text) and s not in (' ', '\n'):
                self._pending_group = True
            else:
                self._pending_group = False

        self.text = self.text[:c] + s + self.text[c:]
        self.cursor = c + len(s)

        # A space or newline ends the coalescing group (but belongs to it)
        if len(s) == 1 and s in (' ', '\n'):
            self._pending_group = False

    def delete(self, n=1):
        """Backspace n characters before the cursor (fewer if at start). Returns deleted text."""
        c = self.cursor
        n = min(n, c)
        if n <= 0:
            return ""
        if self._group_depth == 0:
            self._start_group()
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
                self._start_group()
                self._pending_group = False
            self.text = self.text.replace(old, new)
            self.cursor = len(self.text)
        return count

    def begin_group(self):
        """Start an explicit group (nesting allowed)."""
        self._group_depth += 1
        if self._group_depth == 1:
            self._start_group()
            self._pending_group = False

    def end_group(self):
        """End the innermost explicit group; only the outermost end closes the group."""
        if self._group_depth > 0:
            self._group_depth -= 1
            if self._group_depth == 0:
                self._group_active = False
                self._pending_group = False

    def undo(self):
        """Revert the most recent edit group. Returns True, or False if nothing to undo."""
        self._group_active = False
        self._pending_group = False
        self._group_depth = 0
        if not self._undo_stack:
            return False
        self._redo_stack.append(self._snapshot())
        text, cursor = self._undo_stack.pop()
        self.text = text
        self.cursor = cursor
        return True

    def redo(self):
        """Re-apply the most recently undone group. Returns True, or False if nothing to redo."""
        self._group_active = False
        self._pending_group = False
        self._group_depth = 0
        if not self._redo_stack:
            return False
        self._undo_stack.append(self._snapshot())
        text, cursor = self._redo_stack.pop()
        self.text = text
        self.cursor = cursor
        return True
```