

```python
"""A simple text buffer with a cursor."""

__all__ = ["TextBuffer"]


class TextBuffer:
    def __init__(self, text=""):
        self.text = text
        self.cursor = len(text)
        self._undo_stack = []
        self._redo_stack = []
        self._pending = None
        self._pending_is_typing = False
        self._explicit_depth = 0

    def _end_pending(self):
        if self._pending is not None:
            self._undo_stack.append(self._pending)
            self._redo_stack.clear()
            self._pending = None
            self._pending_is_typing = False

    def _push_group(self, start_text, start_cursor):
        self._undo_stack.append((start_text, start_cursor))
        self._redo_stack.clear()

    def move(self, pos):
        if not 0 <= pos <= len(self.text):
            raise IndexError(pos)
        self._end_pending()
        self.cursor = pos

    def insert(self, s):
        """Insert s at the cursor; cursor moves to the end of the inserted text."""
        if not s:
            return
        c = self.cursor
        start_text = self.text
        start_cursor = c

        if len(s) == 1 and self._explicit_depth == 0:
            if self._pending_is_typing and c == self._pending[1]:
                if s == ' ' or s == '\n':
                    self.text = self.text[:c] + s + self.text[c:]
                    self.cursor = c + 1
                    self._end_pending()
                else:
                    self.text = self.text[:c] + s + self.text[c:]
                    self.cursor = c + 1
                return
            else:
                self._end_pending()
                self._pending = (start_text, start_cursor)
                self._pending_is_typing = True
                self.text = self.text[:c] + s + self.text[c:]
                self.cursor = c + len(s)
                return
        else:
            self._end_pending()
            self.text = self.text[:c] + s + self.text[c:]
            self.cursor = c + len(s)
            return

    def delete(self, n=1):
        """Backspace n characters before the cursor (fewer if at start). Returns deleted text."""
        c = self.cursor
        n = min(n, c)
        if n <= 0:
            return ""
        self._end_pending()
        start_text = self.text
        start_cursor = c
        gone = self.text[c - n:c]
        self.text = self.text[:c - n] + self.text[c:]
        self.cursor = c - n
        self._push_group(start_text, start_cursor)
        return gone

    def replace_all(self, old, new):
        """Replace every occurrence; cursor goes to the end of the text. Returns the count."""
        if not old:
            raise ValueError("empty pattern")
        count = self.text.count(old)
        if count:
            self._end_pending()
            start_text = self.text
            start_cursor = self.cursor
            self.text = self.text.replace(old, new)
            self.cursor = len(self.text)
            self._push_group(start_text, start_cursor)
        return count

    def begin_group(self):
        self._end_pending()
        self._explicit_depth += 1
        if self._explicit_depth == 1:
            self._pending = (self.text, self.cursor)
            self._pending_is_typing = False

    def end_group(self):
        if self._explicit_depth > 0:
            self._explicit_depth -= 1
            if self._explicit_depth == 0:
                if self._pending is not None:
                    self._undo_stack.append(self._pending)
                    self._redo_stack.clear()
                    self._pending = None
                    self._pending_is_typing = False

    def undo(self):
        self._end_pending()
        if not self._undo_stack:
            return False
        state = self._undo_stack.pop()
        self._redo_stack.append((self.text, self.cursor))
        self.text, self.cursor = state
        return True

    def redo(self):
        self._end_pending()
        if not self._redo_stack:
            return False
        state = self._redo_stack.pop()
        self._undo_stack.append((self.text, self.cursor))
        self.text, self.cursor = state
        return True
```