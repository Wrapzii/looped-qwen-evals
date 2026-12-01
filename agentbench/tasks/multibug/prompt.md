The `inventory` package in the current directory (/workspace) is our warehouse ledger. Users report wrong stock
numbers, wrong invoice totals and reports that change between calls. Some tests in `tests/` fail.

Find and fix every bug in `inventory/` so that the package behaves as its docstrings describe. The docstrings are
the specification; the existing tests are not complete, so do not stop at making them pass. Do not change the
public function signatures or the docstrings, and do not edit the tests.

Run the tests with `python3 -m unittest discover -s tests -t .` from /workspace. When you are done, reply with a
short list of each bug you found, the file, and how you fixed it.
