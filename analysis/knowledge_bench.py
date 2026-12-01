#!/usr/bin/env python3
"""Knowledge benchmark client: MMLU-Pro (multiple choice, letter graded) and TriviaQA (factual recall, graded by the
normalized aliases) against an OpenAI-compatible server, C requests in flight, thinking as the chat template does.

usage: knowledge_bench.py --port 8110 --items A.jsonl[,B.jsonl] --out OUT.jsonl [--conc 6] [--max-tokens 8192]
Item: {"id","set": "mmlu_pro"|"triviaqa","category","question", "options"+"answer" (letter) | "aliases"}.
Prints per set: accuracy, mean completion tokens, truncated share; with --compare A.jsonl B.jsonl, a paired table.
stdlib only.
"""
import argparse
import json
import re
import string
import threading
import time
import urllib.request

LET = "ABCDEFGHIJ"


def strip_think(t):
    return t.split("</think>")[-1] if "</think>" in t else t


def norm(s):
    s = s.lower()
    s = "".join(ch for ch in s if ch not in set(string.punctuation))
    s = re.sub(r"\b(a|an|the)\b", " ", s)
    return " ".join(s.split())


def prompt(it):
    if it["set"] == "mmlu_pro":
        opts = "\n".join(f"{LET[i]}. {o}" for i, o in enumerate(it["options"]))
        return (f"{it['question']}\n\n{opts}\n\nAnswer with the letter of the correct option. "
                f"End your reply with a line of the form 'Answer: X'.")
    return f"{it['question']}\n\nAnswer with just the name or short phrase, no explanation."


def grade(it, text):
    ans = strip_think(text or "").strip()
    if it["set"] == "mmlu_pro":
        m = re.findall(r"[Aa]nswer\s*(?:is)?\s*[:：]?\s*\(?\**([A-J])\b", ans)
        got = m[-1] if m else (re.findall(r"\b([A-J])\b", ans)[-1:] or [""])[0]
        return got == it["answer"], got
    n = norm(ans)
    return any(a and (a == n or f" {a} " in f" {n} ") for a in it["aliases"]), ans[:120]


def run(a):
    url = f"http://127.0.0.1:{a.port}/v1"
    model = json.loads(urllib.request.urlopen(url + "/models", timeout=30).read())["data"][0]["id"]
    items = [json.loads(l) for f in a.items.split(",") for l in open(f)]
    lock = threading.Lock()
    nxt = [0]
    res = []

    def worker():
        while True:
            with lock:
                if nxt[0] >= len(items):
                    return
                it = items[nxt[0]]
                nxt[0] += 1
            mt = a.max_tokens if it["set"] == "mmlu_pro" else a.max_tokens_short
            body = {"model": model, "messages": [{"role": "user", "content": prompt(it)}], "max_tokens": mt, "temperature": 0}
            if a.no_think:
                body["chat_template_kwargs"] = {"enable_thinking": False}
            t0 = time.time()
            try:
                req = urllib.request.Request(url + "/chat/completions", data=json.dumps(body).encode(),
                                             headers={"Content-Type": "application/json"})
                r = json.loads(urllib.request.urlopen(req, timeout=7200).read())
                ch = r["choices"][0]
                text = ch["message"].get("content") or ""
                ok, got = grade(it, text)
                rec = {"id": it["id"], "set": it["set"], "category": it["category"], "ok": ok, "got": got,
                       "tokens": r["usage"]["completion_tokens"], "finish": ch.get("finish_reason"),
                       "wall": time.time() - t0}
            except Exception as e:
                rec = {"id": it["id"], "set": it["set"], "category": it["category"], "ok": False, "error": str(e)[:200],
                       "tokens": 0, "finish": "error", "wall": time.time() - t0}
            with lock:
                res.append(rec)

    ts = [threading.Thread(target=worker) for _ in range(a.conc)]
    t0 = time.time()
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    with open(a.out, "w") as f:
        for r in res:
            f.write(json.dumps(r) + "\n")
    summary(res, a.tag or model, time.time() - t0)


def summary(res, tag, wall=None):
    for s in sorted({r["set"] for r in res}):
        rs = [r for r in res if r["set"] == s]
        acc = sum(r["ok"] for r in rs) / len(rs)
        tok = sum(r["tokens"] for r in rs) / len(rs)
        tr = sum(r["finish"] == "length" for r in rs) / len(rs)
        err = sum(r["finish"] == "error" for r in rs)
        print(f"{tag} {s}: {acc:.3f} accuracy on {len(rs)}, {tok:.0f} mean completion tokens, {tr:.0%} truncated, {err} errors"
              + (f", {wall / 60:.1f} min" if wall else ""))


def compare(fa, fb):
    A = {json.loads(l)["id"]: json.loads(l) for l in open(fa)}
    B = {json.loads(l)["id"]: json.loads(l) for l in open(fb)}
    ids = [i for i in A if i in B]
    for s in sorted({A[i]["set"] for i in ids}):
        ss = [i for i in ids if A[i]["set"] == s]
        both = sum(A[i]["ok"] and B[i]["ok"] for i in ss)
        a_only = sum(A[i]["ok"] and not B[i]["ok"] for i in ss)
        b_only = sum(B[i]["ok"] and not A[i]["ok"] for i in ss)
        print(f"{s}: n={len(ss)} A {sum(A[i]['ok'] for i in ss) / len(ss):.3f} B {sum(B[i]['ok'] for i in ss) / len(ss):.3f} "
              f"(both {both}, A only {a_only}, B only {b_only}); tokens A {sum(A[i]['tokens'] for i in ss) / len(ss):.0f} "
              f"B {sum(B[i]['tokens'] for i in ss) / len(ss):.0f}")
        if s == "mmlu_pro":
            for c in sorted({A[i]["category"] for i in ss}):
                cc = [i for i in ss if A[i]["category"] == c]
                print(f"   {c:18s} A {sum(A[i]['ok'] for i in cc) / len(cc):.2f}  B {sum(B[i]['ok'] for i in cc) / len(cc):.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8110)
    ap.add_argument("--items")
    ap.add_argument("--out")
    ap.add_argument("--conc", type=int, default=6)
    ap.add_argument("--max-tokens", type=int, default=8192)
    ap.add_argument("--max-tokens-short", type=int, default=2048)
    ap.add_argument("--tag", default="")
    ap.add_argument("--compare", nargs=2)
    ap.add_argument("--no-think", action="store_true", help="chat_template_kwargs enable_thinking=false")
    a = ap.parse_args()
    if a.compare:
        compare(*a.compare)
    else:
        run(a)
