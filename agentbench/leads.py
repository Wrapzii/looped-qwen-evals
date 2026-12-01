#!/usr/bin/env python3
"""Hypothesis tracking for misleading-lead tasks (offline, from a session's transcript.jsonl).

A task's meta.json may define
  "leads": {"wrong": [regex...], "right": [regex...], "dismiss": [regex...]}
Each tool call (its name + arguments) is classed: `right` if any right regex matches, else `wrong` if any wrong regex
matches, else `neutral`. From the sequence it reports:
  calls_total, calls_wrong, calls_right, frac_wrong (of the classed calls)
  first_right_call / first_right_s   when the agent first touched the real cause (call index, seconds from start)
  wrong_before_right                 wrong-lead calls before that point
  returned_to_wrong                  wrong-lead calls after the first right-lead call (going back to the disproven idea)
  dismissed_wrong_lead               the final answer explicitly rules the wrong lead out (a `dismiss` regex matches);
                                     a text heuristic, reported as such
usage: leads.py RUN_DIR [RUN_DIR ...]   (rows per session; also imported by agentbench.py)
"""
import json
import re
import sys
from pathlib import Path


def analyse(transcript_lines, leads):
    wrong = [re.compile(p, re.I) for p in leads.get("wrong", [])]
    right = [re.compile(p, re.I) for p in leads.get("right", [])]
    dismiss = [re.compile(p, re.I | re.S) for p in leads.get("dismiss", [])]
    t0, seq, final, batch, in_batch = None, [], "", 0, False
    for l in transcript_lines:
        try:
            ev = json.loads(l)
        except ValueError:
            continue
        ts = ev.get("timestamp")
        if t0 is None and isinstance(ts, (int, float)):
            t0 = ts
        if ev.get("type") != "tool_use":
            in_batch = False  # a result or text ends a batch of parallel calls
        if ev.get("type") == "tool_use":
            if not in_batch:
                batch += 1
                in_batch = True
            blob = (ev.get("name") or "") + " " + json.dumps(ev.get("input"), sort_keys=True)
            cls = "right" if any(r.search(blob) for r in right) else "wrong" if any(w.search(blob) for w in wrong) else "neutral"
            seq.append((cls, (ts - t0) / 1000.0 if isinstance(ts, (int, float)) and t0 is not None else None, batch))
        if ev.get("type") == "result" and isinstance(ev.get("text"), str):
            final = ev["text"]
    first = next((i for i, (c, _, _) in enumerate(seq) if c == "right"), None)
    fb = seq[first][2] if first is not None else None  # the batch of parallel calls holding the first right-lead call
    nw = sum(c == "wrong" for c, _, _ in seq)
    nr = sum(c == "right" for c, _, _ in seq)
    return {
        "calls_total": len(seq), "calls_wrong": nw, "calls_right": nr,
        "frac_wrong": round(nw / (nw + nr), 3) if nw + nr else None,
        "first_right_call": first, "first_right_s": None if first is None else seq[first][1],
        "wrong_before_right": sum(c == "wrong" and b < fb for c, _, b in seq) if first is not None else nw,
        "returned_to_wrong": sum(c == "wrong" and b > fb for c, _, b in seq) if first is not None else 0,
        "batches": batch,
        "dismissed_wrong_lead": bool(final) and any(d.search(final) for d in dismiss),
    }


def main():
    here = Path(__file__).resolve().parent / "tasks"
    for d in sys.argv[1:]:
        for res in sorted(Path(d).glob("*-r*/result.json")):
            row = json.loads(res.read_text())
            meta = here / row["task"] / "meta.json"
            leads = json.loads(meta.read_text()).get("leads") if meta.is_file() else None
            if not leads:
                continue
            a = analyse((res.parent / "transcript.jsonl").read_text(errors="replace").splitlines(), leads)
            print(json.dumps({"run": d, "task": row["task"], "rep": row["rep"], "score": row.get("score"), **a}))


if __name__ == "__main__":
    main()
