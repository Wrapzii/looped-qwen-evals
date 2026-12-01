

```python
"""A simple text buffer with a cursor."""

__all__ = ["TextBuffer"]


class TextBuffer:
    def __init__(self, text=""):
        self.text = text
        self.cursor = len(text)
        self._undo_stack = []
        self._redo_stack = []
        self._pending_group = None
        self._group_depth = 0
        self._group_start_state = None

    def _snapshot(self):
        return (self.text, self.cursor)

    def _set_state(self, state):
        self.text, self.cursor = state

    def _commit_pending(self):
        if self._pending_group is not None:
            self._undo_stack.append(self._pending_group)
            self._pending_group = None

    def move(self, pos):
        if not 0 <= pos <= len(self.text):
            raise IndexError(pos)
        self._commit_pending()
        self._redo_stack.clear()
        self.cursor = pos

    def insert(self, s):
        """Insert s at the cursor; cursor moves to the end of the inserted text."""
        if not s:
            return
        self._commit_pending()
        self._redo_stack.clear()
        c = self.cursor
        start_state = self._snapshot()
        self.text = self.text[:c] + s + self.text[c:]
        self.cursor = c + len(s)
        end_state = self._snapshot()

        if self._group_depth == 0 and len(s) == 1:
            if s in (' ', '\n'):
                self._undo_stack.append((start_state, end_state))
            else:
                self._pending_group = (start_state, end_state)

    def delete(self, n=1):
        """Backspace n characters before the cursor (fewer if at start). Returns deleted text."""
        self._commit_pending()
        self._redo_stack.clear()
        c = self.cursor
        n = min(n, c)
        if n <= 0:
            return ""
        start_state = self._snapshot()
        gone = self.text[c - n:c]
        self.text = self.text[:c - n] + self.text[c:]
        self.cursor = c - n
        end_state = self._snapshot()
        self._undo_stack.append((start_state, end_state))
        return gone

    def replace_all(self, old, new):
        """Replace every occurrence; cursor goes to the end of the text. Returns the count."""
        if not old:
            raise ValueError("empty pattern")
        self._commit_pending()
        self._redo_stack.clear()
        start_state = self._snapshot()
        count = self.text.count(old)
        if count:
            self.text = self.text.replace(old, new)
            self.cursor = len(self.text)
        end_state = self._snapshot()
        self._undo_stack.append((start_state, end_state))
        return count

    def begin_group(self):
        self._commit_pending()
        self._redo_stack.clear()
        self._group_depth += 1
        if self._group_depth == 1:
            self._group_start_state = self._snapshot()

    def end_group(self):
        if self._group_depth > 0:
            self._group_depth -= 1
            if self._group_depth == 0:
                self._commit_pending()
                if self._group_start_state is not None:
                    end_state = self._snapshot()
                    if self._group_start_state != end_state:
                        self._undo_stack.append((self._group_start_state, end_state))
                    self._group_start_state = None

    def undo(self):
        self._commit_pending()
        if not self._undo_stack:
            return False
        group = self._undo_stack.pop()
        self._redo_stack.append(self._snapshot())
        self._set_state(group[0])
        return True

    def redo(self):
        if not self._redo_stack:
            return False
        state = self._redo_stack.pop()
        self._undo_stack.append(self._snapshot())
        self._set_state(state)
        return True
```