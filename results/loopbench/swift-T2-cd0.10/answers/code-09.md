

```python
"""A simple text buffer with a cursor."""

__all__ = ["TextBuffer"]


class TextBuffer:
    def __init__(self, text=""):
        self.text = text
        self.cursor = len(text)
        self._undo_stack = []
        self._redo_stack = []
        self._typing_group = None
        self._group_depth = 0
        self._explicit_group_ops = None

    def _end_typing_group(self):
        if self._typing_group is not None:
            self._undo_stack.append(self._typing_group)
            self._typing_group = None

    def _clear_redo(self):
        self._redo_stack = []

    def _apply_op(self, op, forward=True):
        kind = op[0]
        if kind == "insert":
            _, pos, s = op
            if forward:
                self.text = self.text[:pos] + s + self.text[pos:]
                self.cursor = pos + len(s)
            else:
                self.text = self.text[:pos] + self.text[pos + len(s):]
                self.cursor = pos
        elif kind == "delete":
            _, pos, s = op
            if forward:
                self.text = self.text[:pos] + self.text[pos + len(s):]
                self.cursor = pos
            else:
                self.text = self.text[:pos] + s + self.text[pos:]
                self.cursor = pos + len(s)
        elif kind == "replace_all":
            _, old, new = op
            if forward:
                self.text = self.text.replace(old, new)
                self.cursor = len(self.text)
            else:
                self.text = self.text.replace(new, old)
                self.cursor = len(self.text)
        elif kind == "move":
            _, pos = op
            self.cursor = pos

    def _apply_group(self, group, forward=True):
        if forward:
            for op in group:
                self._apply_op(op, forward=True)
        else:
            for op in reversed(group):
                self._apply_op(op, forward=False)

    def move(self, pos):
        if not 0 <= pos <= len(self.text):
            raise IndexError(pos)
        self._end_typing_group()
        self.cursor = pos

    def insert(self, s):
        """Insert s at the cursor; cursor moves to the end of the inserted text."""
        if not s:
            return
        c = self.cursor
        self.text = self.text[:c] + s + self.text[c:]
        self.cursor = c + len(s)

        op = ("insert", c, s)

        if self._group_depth > 0:
            self._explicit_group_ops.append(op)
            self._clear_redo()
            return

        if len(s) == 1:
            if self._typing_group is not None:
                last_op = self._typing_group[-1]
                if last_op[0] == "insert" and last_op[1] + len(last_op[2]) == c:
                    self._typing_group.append(op)
                    self._clear_redo()
                    if s == ' ' or s == '\n':
                        self._end_typing_group()
                    return
            self._typing_group = [op]
            self._clear_redo()
            if s == ' ' or s == '\n':
                self._end_typing_group()
        else:
            self._end_typing_group()
            self._undo_stack.append([op])
            self._clear_redo()

    def delete(self, n=1):
        """Backspace n characters before the cursor (fewer if at start). Returns deleted text."""
        c = self.cursor
        n = min(n, c)
        if n <= 0:
            return ""
        gone = self.text[c - n:c]
        self.text = self.text[:c - n] + self.text[c:]
        self.cursor = c - n

        op = ("delete", c - n, gone)

        if self._group_depth > 0:
            self._explicit_group_ops.append(op)
            self._clear_redo()
        else:
            self._end_typing_group()
            self._undo_stack.append([op])
            self._clear_redo()

        return gone

    def replace_all(self, old, new):
        """Replace every occurrence; cursor goes to the end of the text. Returns the count."""
        if not old:
            raise ValueError("empty pattern")
        count = self.text.count(old)
        if count:
            self.text = self.text.replace(old, new)
            self.cursor = len(self.text)

            op = ("replace_all", old, new)

            if self._group_depth > 0:
                self._explicit_group_ops.append(op)
                self._clear_redo()
            else:
                self._end_typing_group()
                self._undo_stack.append([op])
                self._clear_redo()
        return count

    def begin_group(self):
        self._group_depth += 1
        if self._group_depth == 1:
            self._end_typing_group()
            self._explicit_group_ops = []

    def end_group(self):
        if self._group_depth > 0:
            self._group_depth -= 1
            if self._group_depth == 0:
                if self._explicit_group_ops:
                    self._undo_stack.append(self._explicit_group_ops)
                    self._clear_redo()
                self._explicit_group_ops = None

    def undo(self):
        self._end_typing_group()
        if not self._undo_stack:
            return False
        group = self._undo_stack.pop()
        self._redo_stack.append(group)
        self._apply_group(group, forward=False)
        return True

    def redo(self):
        self._end_typing_group()
        if not self._redo_stack:
            return False
        group = self._redo_stack.pop()
        self._undo_stack.append(group)
        self._apply_group(group, forward=True)
        return True
```