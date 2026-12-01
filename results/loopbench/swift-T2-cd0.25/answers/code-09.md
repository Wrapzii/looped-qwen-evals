

```python
"""A simple text buffer with a cursor."""

__all__ = ["TextBuffer"]


class TextBuffer:
    def __init__(self, text=""):
        self.text = text
        self.cursor = len(text)
        self._undo = []
        self._redo = []
        self._typing_group = None
        self._typing_cursor_before = None
        self._explicit_depth = 0
        self._explicit_ops = None
        self._explicit_cursor_before = None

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
        self._record_insert(c, s)

    def delete(self, n=1):
        """Backspace n characters before the cursor (fewer if at start). Returns deleted text."""
        c = self.cursor
        n = min(n, c)
        if n <= 0:
            return ""
        gone = self.text[c - n:c]
        self.text = self.text[:c - n] + self.text[c:]
        self.cursor = c - n
        self._record_delete(c - n, gone)
        return gone

    def replace_all(self, old, new):
        """Replace every occurrence; cursor goes to the end of the text. Returns the count."""
        if not old:
            raise ValueError("empty pattern")
        count = self.text.count(old)
        if count:
            old_text = self.text
            self.text = self.text.replace(old, new)
            self.cursor = len(self.text)
            self._record_replace_all(old_text, self.text)
        return count

    def begin_group(self):
        if self._explicit_depth == 0:
            self._end_typing_group()
            self._explicit_ops = []
            self._explicit_cursor_before = self.cursor
        self._explicit_depth += 1

    def end_group(self):
        if self._explicit_depth > 0:
            self._explicit_depth -= 1
            if self._explicit_depth == 0:
                ops = self._explicit_ops
                cursor_before = self._explicit_cursor_before
                self._explicit_ops = None
                self._explicit_cursor_before = None
                self._commit_group(ops, cursor_before)

    def undo(self):
        self._end_typing_group()
        if not self._undo:
            return False
        group = self._undo.pop()
        for op in reversed(group["ops"]):
            self._apply_op_reverse(op)
        self.cursor = group["cursor_before"]
        self._redo.append(group)
        return True

    def redo(self):
        self._end_typing_group()
        if not self._redo:
            return False
        group = self._redo.pop()
        for op in group["ops"]:
            self._apply_op_forward(op)
        self.cursor = group["cursor_after"]
        self._undo.append(group)
        return True

    def _end_typing_group(self):
        if self._typing_group is not None:
            self._commit_group(self._typing_group, self._typing_cursor_before)
            self._typing_group = None
            self._typing_cursor_before = None

    def _commit_group(self, ops, cursor_before):
        if not ops:
            return
        cursor_after = self.cursor
        self._undo.append({
            "ops": ops,
            "cursor_before": cursor_before,
            "cursor_after": cursor_after,
        })
        self._redo = []

    def _record_insert(self, pos, s):
        if self._explicit_depth > 0:
            self._explicit_ops.append(("insert", pos, s))
            return
        if len(s) == 1 and self._typing_group is not None:
            expected = self._typing_cursor_before + len(self._typing_group)
            if pos == expected:
                self._typing_group.append(("insert", pos, s))
                if s in (' ', '\n'):
                    self._end_typing_group()
                return
        self._end_typing_group()
        if len(s) == 1:
            self._typing_group = [("insert", pos, s)]
            self._typing_cursor_before = pos
            if s in (' ', '\n'):
                self._end_typing_group()
        else:
            self._commit_group([("insert", pos, s)], pos)

    def _record_delete(self, pos, s):
        self._end_typing_group()
        if self._explicit_depth > 0:
            self._explicit_ops.append(("delete", pos, s))
        else:
            self._commit_group([("delete", pos, s)], pos)

    def _record_replace_all(self, old_text, new_text):
        self._end_typing_group()
        if self._explicit_depth > 0:
            self._explicit_ops.append(("replace_all", old_text, new_text))
        else:
            self._commit_group([("replace_all", old_text, new_text)], len(old_text))

    def _apply_op_forward(self, op):
        kind = op[0]
        if kind == "insert":
            _, pos, s = op
            self.text = self.text[:pos] + s + self.text[pos:]
        elif kind == "delete":
            _, pos, s = op
            self.text = self.text[:pos] + self.text[pos + len(s):]
        elif kind == "replace_all":
            _, old_text, new_text = op
            self.text = new_text

    def _apply_op_reverse(self, op):
        kind = op[0]
        if kind == "insert":
            _, pos, s = op
            self.text = self.text[:pos] + self.text[pos + len(s):]
        elif kind == "delete":
            _, pos, s = op
            self.text = self.text[:pos] + s + self.text[pos:]
        elif kind == "replace_all":
            _, old_text, new_text = op
            self.text = old_text
```