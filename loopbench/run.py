#!/usr/bin/env python3
"""loopbench runner: send each task to an OpenAI-compatible endpoint, keep raw output, grade in docker.

  python3 run.py --base-url http://localhost:8000/v1 --out runs/x [--model M] [--tasks 'rev-*'] [--agentic]

Resumable: (task, rep) pairs already in <out>/results.jsonl are skipped.
"""
import argparse, glob, json, os, sys, threading, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "lib"))
import lbcommon as C
import report

TOOL = {"type": "function", "function": {
    "name": "run_python",
    "description": "Run a Python 3.12 script in an isolated sandbox (no network, standard library only, 30 s limit). "
                   "Returns stdout/stderr. Use print() to see values.",
    "parameters": {"type": "object", "properties": {"code": {"type": "string", "description": "Python source to run"}},
                   "required": ["code"]}}}
AGENTIC_NOTE = ("\n\n(You may call the `run_python` tool to run code while working, up to {n} times. "
                "Your final message must contain the complete answer in the requested format.)")

lock = threading.Lock()


def http_json(url, key, payload=None, timeout=30):
    req = urllib.request.Request(url, data=json.dumps(payload).encode() if payload is not None else None,
                                 headers={"Content-Type": "application/json", **({"Authorization": f"Bearer {key}"} if key else {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())


def stream_chat(args, messages, deadline, tools=None):
    """One streamed completion. Returns dict with content, reasoning, tool_calls, usage, finish_reason, ttft."""
    payload = {"model": args.model, "messages": messages, "stream": True, "stream_options": {"include_usage": True},
               "temperature": args.temperature, "max_tokens": args.max_tokens}
    if args.top_p is not None:
        payload["top_p"] = args.top_p
    if tools:
        payload["tools"] = tools
    req = urllib.request.Request(args.base_url.rstrip("/") + "/chat/completions", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json",
                                          **({"Authorization": f"Bearer {args.api_key}"} if args.api_key else {})})
    t0 = time.time()
    out = {"content": "", "reasoning": "", "tool_calls": {}, "usage": None, "finish_reason": None, "ttft": None,
           "ttft_content": None, "chunks": 0, "error": None}
    try:
        with urllib.request.urlopen(req, timeout=max(5, min(120, deadline - time.time()))) as resp:
            for raw in resp:
                if time.time() > deadline:
                    out["finish_reason"] = "timeout"
                    break
                line = raw.decode("utf8", "replace").strip()
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                try:
                    ev = json.loads(data)
                except Exception:
                    continue
                if ev.get("usage"):
                    out["usage"] = ev["usage"]
                for ch in ev.get("choices") or []:
                    d = ch.get("delta") or {}
                    r = d.get("reasoning") or d.get("reasoning_content") or ""
                    c = d.get("content") or ""
                    if (r or c or d.get("tool_calls")) and out["ttft"] is None:
                        out["ttft"] = time.time() - t0
                    if c and out["ttft_content"] is None:
                        out["ttft_content"] = time.time() - t0
                    if r or c:
                        out["chunks"] += 1
                    out["reasoning"] += r
                    out["content"] += c
                    for tc in d.get("tool_calls") or []:
                        slot = out["tool_calls"].setdefault(tc.get("index", 0), {"id": None, "name": "", "arguments": ""})
                        if tc.get("id"):
                            slot["id"] = tc["id"]
                        fn = tc.get("function") or {}
                        slot["name"] += fn.get("name") or ""
                        slot["arguments"] += fn.get("arguments") or ""
                    if ch.get("finish_reason"):
                        out["finish_reason"] = ch["finish_reason"]
    except Exception as e:  # network error / read timeout
        out["error"] = f"{type(e).__name__}: {e}"
        if time.time() > deadline - 1:
            out["finish_reason"] = "timeout"
        elif out["finish_reason"] is None:
            out["finish_reason"] = "error"
    out["elapsed"] = time.time() - t0
    # split inline <think> if the server does not separate reasoning
    if not out["reasoning"] and "</think>" in out["content"]:
        th, _, rest = out["content"].partition("</think>")
        out["reasoning"] = th.replace("<think>", "")
        out["content"] = rest
    return out


def wait_ready(args, max_wait=600):
    t0 = time.time()
    while time.time() - t0 < max_wait:
        try:
            http_json(args.base_url.rstrip("/") + "/models", args.api_key, timeout=10)
            return True
        except Exception:
            time.sleep(10)
    return False


def run_task(args, td, rep):
    task = C.load_task(td)
    prompt = task["prompt"]
    if args.agentic:
        prompt += AGENTIC_NOTE.format(n=args.max_tool_turns)
    messages = [{"role": "user", "content": prompt}]
    if args.system:
        messages.insert(0, {"role": "system", "content": args.system})
    t0 = time.time()
    deadline = t0 + args.timeout
    turns, tool_log = [], []
    usage_tot = {"prompt_tokens": 0, "completion_tokens": 0}
    usage_missing = False
    final = None
    for turn in range(args.max_tool_turns + 1 if args.agentic else 1):
        r = stream_chat(args, messages, deadline, tools=[TOOL] if args.agentic else None)
        turns.append({k: v for k, v in r.items()})
        if r["usage"]:
            usage_tot["prompt_tokens"] += r["usage"].get("prompt_tokens") or 0
            usage_tot["completion_tokens"] += r["usage"].get("completion_tokens") or 0
        else:
            usage_missing = True
            usage_tot["completion_tokens"] += r["chunks"]  # rough lower bound when cut off
        final = r
        if not (args.agentic and r["tool_calls"] and r["finish_reason"] not in ("timeout", "error")):
            break
        calls = [r["tool_calls"][k] for k in sorted(r["tool_calls"])]
        messages.append({"role": "assistant", "content": r["content"] or None,
                         "tool_calls": [{"id": c["id"] or f"call_{turn}_{i}", "type": "function",
                                         "function": {"name": c["name"], "arguments": c["arguments"]}}
                                        for i, c in enumerate(calls)]})
        for i, c in enumerate(calls):
            try:
                code = json.loads(c["arguments"]).get("code", "")
            except Exception:
                code = c["arguments"]
            if c["name"] != "run_python":
                res = f"unknown tool {c['name']}"
            else:
                sb = C.sandbox_run({"main.py": code}, ["python", "-I", "/w/main.py"], timeout=30)
                res = (sb["stdout"][-3500:] + ("\n[stderr]\n" + sb["stderr"][-1500:] if sb["stderr"].strip() else "")
                       + ("\n[timeout]" if sb.get("timeout") else ""))
            tool_log.append({"code": code, "result": res})
            messages.append({"role": "tool", "tool_call_id": c["id"] or f"call_{turn}_{i}", "content": res or "(no output)"})
        if time.time() > deadline:
            final = dict(final, finish_reason="timeout")
            break
    wall = time.time() - t0
    content = final["content"]
    if args.agentic and final.get("tool_calls") and not content.strip():
        content = turns[-1]["content"]
    reasoning_all = "".join(t["reasoning"] for t in turns)
    g = C.grade_full(td, content, final.get("reasoning", ""), final["finish_reason"])
    content_all = "".join(t["content"] for t in turns)
    ct = usage_tot["completion_tokens"]
    rchars, cchars = len(reasoning_all), len(content_all)
    row = {"task": task["id"], "category": task["category"], "difficulty": task.get("difficulty"), "rep": rep,
           "score": round(g["score"], 4), "subs": g.get("subs", {}), "grade_notes": g.get("notes", ""),
           "completion_tokens": ct, "prompt_tokens": usage_tot["prompt_tokens"],
           "reasoning_tokens_est": round(ct * rchars / (rchars + cchars)) if (rchars + cchars) else 0,
           "usage_missing": usage_missing, "wall_s": round(wall, 2),
           "ttft_s": round(turns[0]["ttft"], 3) if turns[0]["ttft"] is not None else None,
           "ttft_content_s": round(final["ttft_content"], 3) if final.get("ttft_content") is not None else None,
           "finish_reason": final["finish_reason"], "truncated": final["finish_reason"] in C.TRUNCATED,
           "grade_source": g.get("source"), "fallback_raw": g.get("fallback_raw"), "error": final.get("error"), "turns": len(turns),
           "tool_calls": len(tool_log), "content_chars": cchars, "reasoning_chars": rchars}
    raw = {"task": task["id"], "rep": rep, "messages": messages, "turns": turns, "tool_log": tool_log,
           "final_content": content, "row": row}
    return row, raw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://localhost:8000/v1")
    ap.add_argument("--model", default=None, help="default: first id from /v1/models")
    ap.add_argument("--api-key", default=os.environ.get("LOOPBENCH_API_KEY", ""))
    ap.add_argument("--out", required=True)
    ap.add_argument("--tasks", default="*", help="glob over tasks/ dir names, comma-separated allowed")
    ap.add_argument("--concurrency", type=int, default=1)
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--agentic", action="store_true")
    ap.add_argument("--max-tool-turns", type=int, default=8)
    ap.add_argument("--temperature", type=float, default=0.0)
    ap.add_argument("--top-p", type=float, default=None)
    ap.add_argument("--max-tokens", type=int, default=12000)
    ap.add_argument("--timeout", type=float, default=240, help="per-task wall cap (s)")
    ap.add_argument("--budget-min", type=float, default=0, help="stop launching new tasks after this many minutes (0=off)")
    ap.add_argument("--system", default=None)
    args = ap.parse_args()

    if not args.model:
        args.model = http_json(args.base_url.rstrip("/") + "/models", args.api_key)["data"][0]["id"]
    out = Path(args.out)
    (out / "raw").mkdir(parents=True, exist_ok=True)
    tds = []
    for pat in args.tasks.split(","):
        tds += sorted(glob.glob(str(C.TASKS / pat.strip())))
    tds = sorted(set(d for d in tds if (Path(d) / "task.json").exists()))
    done = {(r["task"], r.get("rep", 0)) for r in report.load_results(out)}
    # interleave categories (code, rev, rsn, w2s, code, ...) so a --budget-min cut leaves balanced coverage
    bycat = {}
    for td in tds:
        bycat.setdefault(Path(td).name.split("-")[0], []).append(td)
    order = []
    while any(bycat.values()):
        for k in sorted(bycat):
            if bycat[k]:
                order.append(bycat[k].pop(0))
    jobs = [(td, rep) for rep in range(args.repeat) for td in order if (Path(td).name, rep) not in done]
    meta = {"model": args.model, "base_url": args.base_url, "mode": "agentic" if args.agentic else "single-turn",
            "started": time.strftime("%Y-%m-%d %H:%M:%S"), "temperature": args.temperature, "max_tokens": args.max_tokens,
            "timeout_s": args.timeout, "concurrency": args.concurrency, "repeat": args.repeat, "n_tasks": len(tds)}
    if not (out / "meta.json").exists():
        (out / "meta.json").write_text(json.dumps(meta, indent=1))
    print(f"{len(jobs)} jobs ({len(done)} already done) model={args.model}", flush=True)
    t_start = time.time()
    stopped = []

    def work(job):
        td, rep = job
        if args.budget_min and time.time() - t_start > args.budget_min * 60:
            stopped.append(Path(td).name)
            return
        row, raw = run_task(args, td, rep)
        if row["finish_reason"] == "error":  # connection error (e.g. server restart): wait for it, retry once
            print(f"{row['task']}: connection error ({row['error']}); waiting for server and retrying once", flush=True)
            wait_ready(args)
            row, raw = run_task(args, td, rep)
            row["retried"] = True
        with lock:
            (out / "raw" / f"{row['task']}-r{rep}.json").write_text(json.dumps(raw))
            with open(out / "results.jsonl", "a") as f:
                f.write(json.dumps(row) + "\n")
            print(f"[{time.time() - t_start:7.0f}s] {row['task']:8s} r{rep} score={row['score']:.3f} tok={row['completion_tokens']} "
                  f"wall={row['wall_s']:.0f}s fr={row['finish_reason']}", flush=True)

    with ThreadPoolExecutor(args.concurrency) as ex:
        list(ex.map(work, jobs))
    if stopped:
        print(f"time budget reached; skipped {len(stopped)} tasks: {' '.join(stopped)}")
    print(report.summary_md(out, {"skipped_for_budget": len(stopped)}))


if __name__ == "__main__":
    main()
