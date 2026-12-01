`/workspace/confy` is a half-finished library for the config format specified in `/workspace/SPEC.md`. Includes and
value interpolation are not implemented yet, and the parts that exist do not follow the spec everywhere.

Make `confy.load` implement SPEC.md completely and exactly: every rule, every error case and its required message
content. The tests in `tests/` cover only a few basics; we will grade with a much larger hidden test suite derived
from the spec, so write your own tests for the edge cases as you go. Keep the public API (`confy.load`,
`confy.ConfigError`). Use only the Python standard library.

Run the tests with `python3 -m unittest discover -s tests -t .` from /workspace. When you are done, summarise any
places where you had to interpret the spec.
