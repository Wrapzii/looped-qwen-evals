

```python
"""A simple text buffer with a cursor."""

__all__ = ["TextBuffer"]


class TextBuffer:
    def __init__(self, text=""):
        self.text = text
        self.cursor = len(text)
        self._undo_stack = []
        self._redo_stack = []
        self._typing = None
        self._group_depth = 0
        self._explicit_start = None

    def _push_group(self, start_text, start_cursor):
        if (start_text, start_cursor) != (self.text, self.cursor):
            self._undo_stack.append((start_text, start_cursor))
            self._redo_stack.clear()

    def _end_typing_group(self):
        if self._typing is not None:
            self._push_group(self._typing['text'], self._typing['cursor'])
            self._typing = None

    def move(self, pos):
        if not 0 <= pos <= len(self.text):
            raise IndexError(pos)
        self._end_typing_group()
        self.cursor = pos

    def insert(self, s):
        """Insert s at the cursor; cursor moves to the end of the inserted text."""
        if not s:
            return
        if self._group_depth > 0:
            c = self.cursor
            self.text = self.text[:c] + s + self.text[c:]
            self.cursor = c + len(s)
            return

        if len(s) == 1 and self._typing is not None and self.cursor == self._typing['last_pos']:
            c = self.cursor
            self.text = self.text[:c] + s + self.text[c:]
            self.cursor = c + len(s)
            if s == ' ' or s == '\n':
                self._push_group(self._typing['text'], self._typing['cursor'])
                self._typing = None
            else:
                self._typing['last_pos'] = self.cursor
            return

        self._end_typing_group()

        if len(s) == 1:
            start_text = self.text
            start_cursor = self.cursor
            c = self.cursor
            self.text = self.text[:c] + s + self.text[c:]
            self.cursor = c + len(s)

            if s == ' ' or s == '\n':
                self._push_group(start_text, start_cursor)
            else:
                self._typing = {'text': start_text, 'cursor': start_cursor, 'last_pos': self.cursor}
        else:
            start_text = self.text
            start_cursor = self.cursor
            c = self.cursor
            self.text = self.text[:c] + s + self.text[c:]
            self.cursor = c + len(s)
            self._push_group(start_text, start_cursor)

    def delete(self, n=1):
        """Backspace n characters before the cursor (fewer if at start). Returns deleted text."""
        c = self.cursor
        n = min(n, c)
        if n <= 0:
            return ""
        self._end_typing_group()
        start_text = self.text
        start_cursor = self.cursor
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
            self._end_typing_group()
            start_text = self.text
            start_cursor = self.cursor
            self.text = self.text.replace(old, new)
            self.cursor = len(self.text)
            self._push_group(start_text, start_cursor)
        return count

    def begin_group(self):
        self._group_depth += 1
        if self._group_depth == 1:
            self._end_typing_group()
            self._explicit_start = (self.text, self.cursor)

    def end_group(self):
        if self._group_depth > 0:
            self._group_depth -= 1
            if self._group_depth == 0:
                if self._explicit_start is not None:
                    self._push_group(self._explicit_start[0], self._explicit_start[1])
                    self._explicit_start = None

    def undo(self):
        self._end_typing_group()
        if not self._undo_stack:
            return False
        self._redo_stack.append((self.text, self.cursor))
        text, cursor = self._undo_stack.pop()
        self.text = text
        self.cursor = cursor
        return True

    def redo(self):
        self._end_typing_group()
        if not self._redo_stack:
            return False
        self._undo_stack.append((self.text, self.cursor))
        text, cursor = self._redo_stack.pop()
        self.text = text
        self.cursor = cursor
        return True
```