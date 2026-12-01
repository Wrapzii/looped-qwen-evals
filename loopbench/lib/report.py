"""summary.md generation shared by run.py / regrade.py."""
import json
from collections import Counter, defaultdict
from pathlib import Path


def load_results(out):
    rows = []
    p = Path(out) / "results.jsonl"
    if p.exists():
        for line in p.read_text().splitlines():
            if line.strip():
                rows.append(json.loads(line))
    return rows


def _agg(rows):
    n = len(rows)
    if not n:
        return {}
    sc = sum(r["score"] for r in rows)
    tok = sum(r.get("completion_tokens") or 0 for r in rows)
    wall = sum(r.get("wall_s") or 0 for r in rows)
    ttft = [r["ttft_s"] for r in rows if r.get("ttft_s") is not None]
    return {"n": n, "score": sc / n, "tokens": tok / n, "reason_tokens": sum(r.get("reasoning_tokens_est") or 0 for r in rows) / n,
            "wall": wall / n, "ttft": (sum(ttft) / len(ttft)) if ttft else None,
            "per_1k": 1000 * sc / tok if tok else 0.0, "per_min": 60 * sc / wall if wall else 0.0,
            "fr": Counter(r.get("finish_reason") for r in rows),
            "trunc": sum(r.get("finish_reason") in ("length", "timeout", "error") for r in rows),
            "fallback": sum(r.get("grade_source") == "reasoning-fallback" and r["score"] > 0 for r in rows),
            "score_untrunc": (lambda u: sum(x["score"] for x in u) / len(u) if u else None)(
                [r for r in rows if r.get("finish_reason") not in ("length", "timeout", "error")]), "full": sum(r["score"] >= 0.999 for r in rows),
            "zero": sum(r["score"] <= 0.001 for r in rows)}


def summary_md(out, meta=None):
    rows = load_results(out)
    meta = meta or {}
    mp = Path(out) / "meta.json"
    if mp.exists():
        meta = {**json.loads(mp.read_text()), **meta}
    L = [f"# loopbench summary: {Path(out).name}", ""]
    for k in ("model", "base_url", "mode", "started", "temperature", "max_tokens", "timeout_s", "concurrency", "repeat"):
        if k in meta:
            L.append(f"- {k}: `{meta[k]}`")
    L.append("")
    cats = defaultdict(list)
    for r in rows:
        cats[r["category"]].append(r)
    L.append("| category | n | score | full | zero | truncated (rate) | score if not truncated | partial from truncated | "
             "mean compl. tok | mean reason tok (est) | mean wall s | mean TTFT s | score/1k tok | score/min | finish_reason |")
    L.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for name, rs in sorted(cats.items()) + [("OVERALL", rows)]:
        a = _agg(rs)
        if not a:
            continue
        fr = ", ".join(f"{k}:{v}" for k, v in sorted(a["fr"].items(), key=lambda x: str(x[0])))
        su = "-" if a["score_untrunc"] is None else f"{a['score_untrunc']:.3f}"
        tt = "-" if a["ttft"] is None else f"{a['ttft']:.2f}"
        L.append(f"| {name} | {a['n']} | {a['score']:.3f} | {a['full']} | {a['zero']} | {a['trunc']} ({a['trunc'] / a['n']:.0%}) | "
                 f"{su} | {a['fallback']} | {a['tokens']:.0f} | {a['reason_tokens']:.0f} | {a['wall']:.1f} | {tt} | "
                 f"{a['per_1k']:.3f} | {a['per_min']:.3f} | {fr} |")
    L += ["", "## Per task", "", "| task | rep | score | compl. tok | wall s | finish | graded from | notes |", "|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: (r["task"], r.get("rep", 0))):
        note = (r.get("grade_notes") or "").replace("|", "/").replace("\n", " ")[:90]
        L.append(f"| {r['task']} | {r.get('rep', 0)} | {r['score']:.3f} | {r.get('completion_tokens')} | {r.get('wall_s', 0):.1f} | "
                 f"{r.get('finish_reason')} | {r.get('grade_source', 'content')} | {note} |")
    md = "\n".join(L) + "\n"
    (Path(out) / "summary.md").write_text(md)
    return md
