#!/usr/bin/env python3
"""Validate every result folder and regenerate results/RESULTS.xlsx and results/RESULTS.md.

Layout (one folder per model / configuration):
  results/<benchmark>/<name>/meta.json        who / what / how (see README "Submitting results")
  results/<benchmark>/<name>/results.jsonl    one line per task (or per session), as written by the runners
  results/<benchmark>/<name>/answers/         optional: final answers, for loopbench re-grading
benchmark = loopbench | agentbench | combined

usage: python3 results/build.py            # validate + write RESULTS.xlsx and RESULTS.md
       python3 results/build.py --check    # validate only (CI on pull requests); exit 1 on any problem
Requires openpyxl for the spreadsheet (pip install openpyxl).
"""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BENCHES = ["loopbench", "agentbench", "combined"]
LB_CATS = ["code", "reasoning", "reverse", "w2s"]
META_REQUIRED = ["name", "model", "description", "settings", "date", "submitted_by"]
ROW_REQUIRED = {"loopbench": ["task", "category", "score", "completion_tokens", "finish_reason"],
                "agentbench": ["task", "score", "tool_calls", "wall_s"],
                "combined": ["task", "score", "tool_calls", "wall_s"]}


def known_tasks(bench):
    if bench == "loopbench":
        d = ROOT / "loopbench" / "tasks"
    elif bench == "agentbench":
        d = ROOT / "agentbench" / "tasks"
    else:
        d = ROOT / "agentbench" / "tasks_lb"
    return {p.name for p in d.iterdir() if p.is_dir()} if d.is_dir() else None


def load_all():
    entries, problems = [], []
    for bench in BENCHES:
        bdir = HERE / bench
        if not bdir.is_dir():
            continue
        tasks = known_tasks(bench)
        for d in sorted(p for p in bdir.iterdir() if p.is_dir()):
            where = f"results/{bench}/{d.name}"
            try:
                meta = json.loads((d / "meta.json").read_text())
            except (OSError, ValueError) as e:
                problems.append(f"{where}: meta.json missing or invalid ({e})")
                continue
            miss = [k for k in META_REQUIRED if k not in meta]
            if miss:
                problems.append(f"{where}: meta.json lacks {miss}")
            if meta.get("name") != d.name:
                problems.append(f"{where}: meta.json name {meta.get('name')!r} must equal the folder name")
            rows = []
            try:
                for i, l in enumerate((d / "results.jsonl").read_text().splitlines(), 1):
                    if not l.strip():
                        continue
                    r = json.loads(l)
                    bad = [k for k in ROW_REQUIRED[bench] if k not in r]
                    if bad:
                        problems.append(f"{where}/results.jsonl:{i}: missing {bad}")
                        continue
                    if not isinstance(r["score"], (int, float)) or not 0 <= r["score"] <= 1:
                        problems.append(f"{where}/results.jsonl:{i}: score must be a number in [0, 1]")
                        continue
                    if tasks is not None and r["task"] not in tasks:
                        problems.append(f"{where}/results.jsonl:{i}: unknown task {r['task']!r}")
                        continue
                    rows.append(r)
            except (OSError, ValueError) as e:
                problems.append(f"{where}: results.jsonl missing or invalid ({e})")
                continue
            if not rows:
                problems.append(f"{where}: no valid result rows")
                continue
            entries.append({"bench": bench, "name": d.name, "meta": meta, "rows": rows})
    return entries, problems


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else None


def summarize(e):
    rs = e["rows"]
    s = {"name": e["name"], "model": e["meta"].get("model", ""), "loop": e["meta"].get("loop", ""),
         "description": e["meta"].get("description", ""), "submitted_by": e["meta"].get("submitted_by", ""),
         "date": e["meta"].get("date", ""), "n": len(rs), "score": mean(r["score"] for r in rs)}
    if e["bench"] == "loopbench":
        by = defaultdict(list)
        for r in rs:
            by[r["category"]].append(r["score"])
        for c in LB_CATS:
            s[c] = mean(by[c])
        s["tokens"] = mean(r["completion_tokens"] for r in rs)
        s["cut"] = sum(r.get("finish_reason") in ("length", "timeout") for r in rs)
    else:
        s["tasks"] = len({r["task"] for r in rs})
        s["calls"] = mean(r.get("tool_calls", 0) for r in rs)
        s["minutes"] = mean(r.get("wall_s", 0) for r in rs) / 60
        s["worst_minutes"] = max(r.get("wall_s", 0) for r in rs) / 60
        s["repeated"] = sum(r.get("repeated_calls", 0) for r in rs)
        s["tokens"] = sum(r.get("completion_tokens") or 0 for r in rs)
        s["solved"] = sum(r["score"] >= 0.999 for r in rs)
    return s


SUMMARY_COLS = {
    "loopbench": [("Config", "name"), ("Model", "model"), ("Loop", "loop"), ("Tasks", "n"), ("Score", "score"),
                  ("Code", "code"), ("Reasoning", "reasoning"), ("Reverse", "reverse"), ("W2S", "w2s"),
                  ("Mean tokens", "tokens"), ("Cut at cap", "cut"), ("Description", "description"),
                  ("Submitted by", "submitted_by"), ("Date", "date")],
    "agentbench": [("Config", "name"), ("Model", "model"), ("Loop", "loop"), ("Sessions", "n"), ("Tasks", "tasks"),
                   ("Score", "score"), ("Fully solved", "solved"), ("Mean tool calls", "calls"),
                   ("Mean minutes", "minutes"), ("Worst minutes", "worst_minutes"), ("Repeated calls", "repeated"),
                   ("Completion tokens", "tokens"), ("Description", "description"), ("Submitted by", "submitted_by"),
                   ("Date", "date")],
}
SUMMARY_COLS["combined"] = SUMMARY_COLS["agentbench"]
SCORE_KEYS = {"score", "code", "reasoning", "reverse", "w2s"}


def fmt(k, v):
    if v is None:
        return "–"
    if k in SCORE_KEYS:
        return f"{v:.3f}"
    if isinstance(v, float):
        return f"{v:,.1f}" if k in ("minutes", "worst_minutes", "calls") else f"{v:,.0f}"
    if isinstance(v, int):
        return f"{v:,}"
    return str(v).replace("|", "\\|")


def per_task(entries):
    """{task: {config: mean score over reps}}"""
    t = defaultdict(dict)
    for e in entries:
        by = defaultdict(list)
        for r in e["rows"]:
            by[r["task"]].append(r["score"])
        for k, v in by.items():
            t[k][e["name"]] = mean(v)
    return t


def write_md(groups, path):
    out = ["# Results", "",
           "Generated by `results/build.py` from every `results/<benchmark>/<config>/` folder. Do not edit by hand.",
           "Per-task and per-session tables, viewable right here on GitHub: [tables/](tables). "
           "Everything as one spreadsheet (download, then open in Excel / LibreOffice / Google Sheets): "
           "[RESULTS.xlsx](RESULTS.xlsx).", ""]
    for bench, entries in groups.items():
        cols = SUMMARY_COLS[bench]
        sums = sorted((summarize(e) for e in entries), key=lambda s: (-s["n"], -s["score"]))
        out += [f"## {bench}", "", "| " + " | ".join(h for h, _ in cols) + " |", "|" + "---|" * len(cols)]
        out += ["| " + " | ".join(fmt(k, s.get(k)) for _, k in cols) + " |" for s in sums]
        out.append("")
    path.write_text("\n".join(out))


def write_xlsx(groups, path):
    from openpyxl import Workbook
    from openpyxl.formatting.rule import ColorScaleRule
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter

    head_font, head_fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="305496")
    scale = ColorScaleRule(start_type="num", start_value=0, start_color="F8696B",
                           mid_type="num", mid_value=0.5, mid_color="FFEB84",
                           end_type="num", end_value=1, end_color="63BE7B")

    tables = HERE / "tables"
    tables.mkdir(exist_ok=True)
    for old in tables.glob("*.csv"):
        old.unlink()

    def sheet(wb, title, header, rows, score_cols=(), widths=None, num_fmt=None):
        # every sheet is also written as CSV: GitHub renders CSV as a table but cannot preview .xlsx
        with open(tables / (title.replace(" ", "-") + ".csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(header)
            for r in rows:
                w.writerow([f"{v:.4g}" if isinstance(v, float) else ("" if v is None else v) for v in r])
        ws = wb.create_sheet(title[:31])
        ws.append(header)
        for c in ws[1]:
            c.font, c.fill = head_font, head_fill
            c.alignment = Alignment(wrap_text=True, vertical="center")
        for r in rows:
            ws.append(r)
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
        for i, h in enumerate(header, 1):
            col = get_column_letter(i)
            ws.column_dimensions[col].width = (widths or {}).get(h, max(10, min(40, len(str(h)) + 4)))
            if i in score_cols and len(rows):
                ws.conditional_formatting.add(f"{col}2:{col}{len(rows) + 1}", scale)
                for cell in ws[col][1:]:
                    cell.number_format = "0.00"
            elif num_fmt and h in num_fmt:
                for cell in ws[col][1:]:
                    cell.number_format = num_fmt[h]
        return ws

    wb = Workbook()
    readme = wb.active
    readme.title = "README"
    for line in ["looped-qwen-evals results",
                 "Generated by results/build.py from results/<benchmark>/<config>/. Do not edit by hand: add a",
                 "result folder (meta.json + results.jsonl) in a pull request and this file is rebuilt.",
                 "",
                 "Sheets:",
                 "  <benchmark> summary   one row per configuration; complete runs first, then by score",
                 "  <benchmark> per task  one row per task, one column per configuration (mean score over reps)",
                 "  <benchmark> sessions  every agent session (agentbench / combined)",
                 "Scores are 0-1. Colour: red = 0, yellow = 0.5, green = 1."]:
        readme.append([line])
    readme.column_dimensions["A"].width = 100
    readme["A1"].font = Font(bold=True, size=14)

    for bench, entries in groups.items():
        cols = SUMMARY_COLS[bench]
        sums = sorted((summarize(e) for e in entries), key=lambda s: (-s["n"], -s["score"]))
        header = [h for h, _ in cols]
        rows = [[s.get(k) for _, k in cols] for s in sums]
        sheet(wb, f"{bench} summary", header, rows,
              score_cols=[i for i, (_, k) in enumerate(cols, 1) if k in SCORE_KEYS],
              widths={"Config": 26, "Model": 24, "Description": 60, "Submitted by": 24},
              num_fmt={"Mean tokens": "#,##0", "Completion tokens": "#,##0", "Mean tool calls": "0.0",
                       "Mean minutes": "0.0", "Worst minutes": "0.0"})
        names = [s["name"] for s in sums]
        pt = per_task(entries)
        cat = {r["task"]: r.get("category", "") for e in entries for r in e["rows"]}
        rows = [[t, cat.get(t, "")] + [pt[t].get(n) for n in names] for t in sorted(pt)]
        sheet(wb, f"{bench} per task", ["Task", "Category"] + names, rows,
              score_cols=range(3, 3 + len(names)), widths={"Task": 14, **{n: 14 for n in names}})
        if bench != "loopbench":
            keys = ["task", "rep", "score", "tool_calls", "repeated_calls", "turns", "wall_s", "completion_tokens", "notes"]
            rows = [[e["name"]] + [r.get(k) for k in keys] for e in entries for r in e["rows"]]
            sheet(wb, f"{bench} sessions", ["Config"] + keys, rows, score_cols=[4],
                  widths={"Config": 26, "notes": 60}, num_fmt={"wall_s": "0", "completion_tokens": "#,##0"})
    wb.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="validate only")
    a = ap.parse_args()
    entries, problems = load_all()
    for p in problems:
        print("PROBLEM", p)
    groups = {b: [e for e in entries if e["bench"] == b] for b in BENCHES}
    groups = {b: v for b, v in groups.items() if v}
    print(f"{len(entries)} result folders valid: " + ", ".join(f"{b} {len(v)}" for b, v in groups.items()))
    if problems:
        sys.exit(1)
    if not a.check:
        write_md(groups, HERE / "RESULTS.md")
        write_xlsx(groups, HERE / "RESULTS.xlsx")
        print("wrote results/RESULTS.md, results/RESULTS.xlsx and results/tables/*.csv")


if __name__ == "__main__":
    main()
