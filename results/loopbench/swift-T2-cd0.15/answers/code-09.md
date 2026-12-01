

```python
"""A simple text buffer with a cursor."""

__all__ = ["TextBuffer"]


class TextBuffer:
    def __init__(self, text=""):
        self.text = text
        self.cursor = len(text)
        self._undo_stack = []
        self._redo_stack = []
        self._current_group_start = None
        self._typing_active = False
        self._group_depth = 0
        self._explicit_group_start = None

    def _commit_group(self):
        """Commit the current pending group to the undo stack."""
        if self._current_group_start is not None:
            self._undo_stack.append(self._current_group_start)
            self._current_group_start = None
            self._typing_active = False
            self._redo_stack.clear()

    def _start_group(self, typing=False):
        """Start a new group."""
        self._current_group_start = (self.text, self.cursor)
        self._typing_active = typing

    def move(self, pos):
        if not 0 <= pos <= len(self.text):
            raise IndexError(pos)
        if self._group_depth > 0:
            # In explicit group: move is part of the group
            self.cursor = pos
        else:
            # Break coalescing: commit current group if any
            self._commit_group()
            self.cursor = pos
            # move() alone is not undoable; do not start a new group

    def insert(self, s):
        """Insert s at the cursor; cursor moves to the end of the inserted text."""
        if not s:
            return
        c = self.cursor
        self.text = self.text[:c] + s + self.text[c:]
        self.cursor = c + len(s)

        if self._group_depth > 0:
            # Inside an explicit group: no coalescing logic
            return

        if len(s) == 1 and s not in (' ', '\n'):
            # Single non-whitespace character: coalesce into typing group
            if self._typing_active:
                pass  # already in a typing group
            else:
                self._start_group(typing=True)
        elif len(s) == 1 and s in (' ', '\n'):
            # Space or newline: belongs to the group but ends it
            if self._typing_active:
                self._commit_group()
            else:
                self._start_group(typing=False)
                self._commit_group()
        else:
            # Multi-character insert: its own group
            self._start_group(typing=False)
            self._commit_group()

    def delete(self, n=1):
        """Backspace n characters before the cursor (fewer if at start). Returns deleted text."""
        c = self.cursor
        n = min(n, c)
        if n <= 0:
            return ""
        gone = self.text[c - n:c]
        self.text = self.text[:c - n] + self.text[c:]
        self.cursor = c - n

        if self._group_depth > 0:
            # Inside an explicit group
            return gone

        # Each delete is its own group
        self._start_group(typing=False)
        self._commit_group()
        return gone

    def replace_all(self, old, new):
        """Replace every occurrence; cursor goes to the end of the text. Returns the count."""
        if not old:
            raise ValueError("empty pattern")
        count = self.text.count(old)
        if count:
            self.text = self.text.replace(old, new)
            self.cursor = len(self.text)

        if self._group_depth > 0:
            # Inside an explicit group
            return count

        # replace_all is its own group (only if something changed)
        if count:
            self._start_group(typing=False)
            self._commit_group()
        return count

    def begin_group(self):
        """Begin an explicit group. Nesting allowed; only the outermost end_group closes it."""
        self._group_depth += 1
        if self._group_depth == 1:
            # Commit any pending typing group before starting explicit group
            self._commit_group()
            self._explicit_group_start = (self.text, self.cursor)

    def end_group(self):
        """End an explicit group. Only the outermost end_group() closes the group."""
        if self._group_depth <= 0:
            return
        self._group_depth -= 1
        if self._group_depth == 0:
            if self._explicit_group_start is not None:
                self._undo_stack.append(self._explicit_group_start)
                self._explicit_group_start = None
                self._redo_stack.clear()

    def undo(self):
        """Revert the most recent edit group. Returns True if successful, False if nothing to undo."""
        # End any pending typing group
        self._commit_group()

        if not self._undo_stack:
            return False

        # Push current state onto redo stack
        self._redo_stack.append((self.text, self.cursor))

        # Pop and restore previous state
        text, cursor = self._undo_stack.pop()
        self.text = text
        self.cursor = cursor
        return True

    def redo(self):
        """Re-apply the most recently undone group. Returns True if successful, False if nothing to redo."""
        # End any pending typing group
        self._commit_group()

        if not self._redo_stack:
            return False

        # Push current state onto undo stack
        self._undo_stack.append((self.text, self.cursor))

        # Pop and restore future state
        text, cursor = self._redo_stack.pop()
        self.text = text
        self.cursor = cursor
        return True
```