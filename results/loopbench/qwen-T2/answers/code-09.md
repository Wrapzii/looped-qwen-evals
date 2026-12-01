

```python
"""A simple text buffer with a cursor and undo/redo support."""

__all__ = ["TextBuffer"]


class TextBuffer:
    def __init__(self, text=""):
        self.text = text
        self.cursor = len(text)
        self._undo = []
        self._redo = []
        self._typing = False
        self._group_depth = 0
        self._group_snap = None

    def _snapshot(self):
        return (self.text, self.cursor)

    def _push_undo(self):
        if self._group_depth > 0:
            return
        self._undo.append(self._snapshot())
        self._redo.clear()

    def move(self, pos):
        if not 0 <= pos <= len(self.text):
            raise IndexError(pos)
        self.cursor = pos
        self._typing = False

    def insert(self, s):
        """Insert s at the cursor; cursor moves to the end of the inserted text."""
        if not s:
            return
        c = self.cursor
        if (self._typing
                and len(s) == 1
                and c == len(self.text)
                and s not in (' ', '\n')):
            # Coalesce into the existing typing group.
            self.text = self.text[:c] + s + self.text[c:]
            self.cursor = c + 1
            return
        # Start a new undo group.
        self._push_undo()
        self.text = self.text[:c] + s + self.text[c:]
        self.cursor = c + len(s)
        if len(s) == 1 and s not in (' ', '\n') and self.cursor == len(self.text):
            self._typing = True
        else:
            self._typing = False

    def delete(self, n=1):
        """Backspace n characters before the cursor (fewer if at start). Returns deleted text."""
        c = self.cursor
        n = min(n, c)
        if n <= 0:
            return ""
        self._push_undo()
        self._typing = False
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
            self._push_undo()
            self._typing = False
            self.text = self.text.replace(old, new)
            self.cursor = len(self.text)
        return count

    def begin_group(self):
        """Start an explicit undo group (nestable)."""
        if self._group_depth == 0:
            self._group_snap = self._snapshot()
            self._typing = False
        self._group_depth += 1

    def end_group(self):
        """End the innermost explicit group; the outermost end commits the group."""
        if self._group_depth > 0:
            self._group_depth -= 1
            if self._group_depth == 0:
                if self._group_snap is not None:
                    if (self.text, self.cursor) != self._group_snap:
                        self._undo.append(self._group_snap)
                        self._redo.clear()
                self._group_snap = None

    def undo(self):
        """Revert the most recent edit group. Returns True if something was undone."""
        self._typing = False
        if not self._undo:
            return False
        self._redo.append(self._snapshot())
        self.text, self.cursor = self._undo.pop()
        return True

    def redo(self):
        """Re-apply the most recently undone group. Returns True if something was redone."""
        self._typing = False
        if not self._redo:
            return False
        self._undo.append(self._snapshot())
        self.text, self.cursor = self._redo.pop()
        return True
```