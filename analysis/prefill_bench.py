#!/usr/bin/env python3
"""Clean prefill throughput: one request at a time (no peers), a fresh prompt of about N tokens each (a unique
header, so the prefix cache cannot serve it), max_tokens 1. Times come from the server's REQ_DONE (prompt, cached,
ttft_s), read from the server log between the start and end marks.

The filler is real text (the loopbench task prompts, concatenated and repeated), so tokenization is realistic.

usage: prefill_bench.py --port 8110 --log SERVER_LOG [--sizes 4096,16384,65536] [--reps 2] [--tag T] [--out OUT.json]
stdlib only.
"""
from pathlib import Path
import argparse
import glob
import json
import os
import time
import urllib.request

ap = argparse.ArgumentParser()
ap.add_argument("--port", type=int, default=8110)
ap.add_argument("--log", required=True)
ap.add_argument("--sizes", default="4096,16384,65536")
ap.add_argument("--reps", type=int, default=2)
ap.add_argument("--tasks", default=str(Path(__file__).resolve().parent.parent / "loopbench" / "tasks"))
ap.add_argument("--tag", default="")
ap.add_argument("--out")
a = ap.parse_args()

url = f"http://127.0.0.1:{a.port}/v1"
model = json.loads(urllib.request.urlopen(url + "/models", timeout=30).read())["data"][0]["id"]
corpus = "\n\n".join(open(p, encoding="utf-8").read() for p in sorted(glob.glob(os.path.join(a.tasks, "*", "prompt.md"))))
CHARS_PER_TOKEN = 3.6  # rough; the server reports the real count


def ask(text):
    body = {"model": model, "messages": [{"role": "user", "content": text}], "max_tokens": 1, "temperature": 0,
            "chat_template_kwargs": {"enable_thinking": False}}
    req = urllib.request.Request(url + "/chat/completions", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    t0 = time.time()
    urllib.request.urlopen(req, timeout=3600).read()
    return time.time() - t0


log0 = os.path.getsize(a.log)
ask("warm-up " + corpus[:2000])
plan = []
for n in [int(x) for x in a.sizes.split(",")]:
    need = int(n * CHARS_PER_TOKEN)
    for r in range(a.reps):
        head = f"[run {time.time_ns()} size {n} rep {r}] Summarise the following material in one word.\n\n"
        body = (corpus * (need // len(corpus) + 1))[: need - len(head)]
        plan.append((n, r, ask(head + body)))

with open(a.log, "rb") as f:
    f.seek(log0)
    lines = [l.decode("utf-8", "replace") for l in f if l.startswith(b"REQ_DONE")]
reqs = []
for l in lines:
    kv = dict(x.split("=", 1) for x in l.split()[1:] if "=" in x)
    try:
        reqs.append({k: float(kv[k]) for k in ("prompt", "cached", "ttft_s")})
    except (KeyError, ValueError):
        pass
reqs = reqs[1:]  # the warm-up
rows = []
for (n, r, wall), q in zip(plan, reqs):
    new = q["prompt"] - q["cached"]
    rows.append({"size": n, "rep": r, "prompt": q["prompt"], "cached": q["cached"], "ttft_s": q["ttft_s"], "wall_s": wall,
                 "prefill_tok_s": new / q["ttft_s"] if q["ttft_s"] > 0 else 0.0})
print(f"{a.tag or model}: prefill, one request at a time")
for n in sorted({r["size"] for r in rows}):
    rs = [r for r in rows if r["size"] == n]
    print(f"  ~{n:>6} tokens: {sum(r['prefill_tok_s'] for r in rs) / len(rs):7.0f} tok/s  "
          f"(ttft {sum(r['ttft_s'] for r in rs) / len(rs):6.2f} s, prompt {rs[0]['prompt']:.0f}, cached {max(r['cached'] for r in rs):.0f})")
if a.out:
    json.dump({"tag": a.tag, "rows": rows}, open(a.out, "w"), indent=1)
