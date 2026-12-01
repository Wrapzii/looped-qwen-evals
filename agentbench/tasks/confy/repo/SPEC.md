# confy file format

`confy.load(path)` reads a confy file and returns `dict[str, dict[str, str]]`: section name -> key -> fully
resolved value. Every error is raised as `confy.ConfigError` (a subclass of `Exception`) whose message contains the
word given below in **bold**.

## Lines

- Leading and trailing whitespace of every line is ignored. Blank lines are ignored.
- A line whose first character is `#` or `;` is a comment. Comments only exist as whole lines: `a = b # c` has the
  value `b # c`.
- `[name]` starts a section. Names are trimmed. A section header may appear more than once: the sections merge.
- `key = value` sets a key in the current section. Key and value are trimmed; the value may be empty and may contain
  `=` (only the first `=` separates). A key before any section header is an error: **section**.
- A later assignment to the same section/key replaces the earlier one (in reading order, see includes).
- `@include <path>` (only at the start of a line) reads another confy file as if its lines were inserted there.
  A relative path is relative to the directory of the file containing the directive. After the included file, the
  current section is whatever it was before the directive (an included file does not change it). An included
  file starts with no current section. A missing file: **missing**. A file that (directly or indirectly) includes
  itself: **cycle**.
- Any other non-blank line is an error: **syntax**, and the message must contain the file name and the 1-based line
  number as `<file>:<line>`.

## Values

After all files are read, every value is resolved:

- `${key}` is replaced by the resolved value of `key` in the same section.
- `${section:key}` is replaced by the resolved value of `key` in `section`.
- `$$` is a literal `$`. A `$` followed by anything else, or a `${` without a closing `}`, is kept literally.
- References resolve recursively. A reference to a key that does not exist: **undefined**. A reference that leads
  back to itself (directly or indirectly): **cycle**.
- Resolution uses the final value of each key (after every override), wherever the reference appears.
- The resolved value of a referenced key is inserted as-is and is not scanned again. Example: with `a = $${x}` and
  `b = ${a}`, `a` resolves to the text `${x}` and `b` also resolves to the text `${x}` (not to the value of `x`).
