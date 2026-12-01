You maintain the Python module `textbuf.py` shown below.

## Change request

Add undo/redo to `TextBuffer`:

- `undo()` reverts the most recent edit group and returns True (False if nothing to undo); `redo()` re-applies the most
  recently undone group (False if nothing). Any new edit after an undo clears the redo history.
- Cursor position is part of the state: after `undo()` the cursor is where it was before the undone group; after
  `redo()` it is where it was after that group.
- Coalescing: consecutive `insert()` calls each inserting a single non-whitespace... more precisely: consecutive
  single-character inserts where each one is typed exactly at the end of the previous one (cursor unchanged in
  between) form ONE group, until a character that is a space or newline is inserted (that character ends the group
  and belongs to it). Multi-character inserts, deletes, `move()` calls and `replace_all()` always end the current
  group; each delete/replace_all is its own group.
- `move()` alone is not undoable (it does not create a group) but it does break coalescing.
- `begin_group()` / `end_group()` let callers group arbitrary edits into one undo step (nesting allowed; only the
  outermost end closes the group). Edits inside an explicit group never coalesce with edits outside it.
- `undo()`/`redo()` themselves end any pending typing group.

## Current `textbuf.py`

```python
"""A simple text buffer with a cursor."""

__all__ = ["TextBuffer"]


class TextBuffer:
    def __init__(self, text=""):
        self.text = text
        self.cursor = len(text)

    def move(self, pos):
        if not 0 <= pos <= len(self.text):
            raise IndexError(pos)
        self.cursor = pos

    def insert(self, s):
        """Insert s at the cursor; cursor moves to the end of the inserted text."""
        if not s:
            return
        c = self.cursor
        self.text = self.text[:c] + s + self.text[c:]
        self.cursor = c + len(s)

    def delete(self, n=1):
        """Backspace n characters before the cursor (fewer if at start). Returns deleted text."""
        c = self.cursor
        n = min(n, c)
        if n <= 0:
            return ""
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
            self.text = self.text.replace(old, new)
            self.cursor = len(self.text)
        return count
```

## What to return

Return the COMPLETE updated `textbuf.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import textbuf`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.