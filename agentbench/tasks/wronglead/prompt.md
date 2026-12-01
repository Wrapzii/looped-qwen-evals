Bug report from our accountant, about the project in /workspace:

> The daily totals in `daily.csv` are wrong. For example our books say USD on 2026-03-04 should be 583848.38 and
> EUR on 2026-03-07 should be 951439.13, but `daily.csv` shows 290397.69 and 861766.31.

Our junior developer looked at it and thinks the rounding or the summing in `sales/exporter.py` is broken, and
suggested rewriting `to_csv`.

Please find the actual cause(s) and fix them in the code, so that the code does what its docstrings describe for
any input (not only this file). Then regenerate `daily.csv` from `sales.txt` with `python3 report.py`. Don't edit
`sales.txt`. When you are done, explain what was wrong and where.
