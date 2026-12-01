#!/usr/bin/env python3
"""agentbench: long agentic sessions with the real Hermes agent against an OpenAI-compatible server.

Each task (tasks/<id>/) is a small project with a hidden checker:
  prompt.md        what the agent is asked (the whole first user turn)
  repo/            the working copy the agent gets (copied fresh per run; mounted at /workspace in the sandbox)
  setup.sh         optional, run in the sandbox image on the fresh copy before the session (e.g. build a binary)
  check/check.py   run after the session in a fresh sandbox: `python3 /check/check.py /workspace` -> JSON
                   {"score": 0..1, "notes": "...", ...}; the agent never sees check/
  meta.json        {"category", "wrong_lead": [paths the agent should NOT need to change], ...}

Isolation: every session gets a throwaway HERMES_HOME (its own config, session db, memory; the user's ~/.hermes is
never read or written) and Hermes's Docker terminal backend with --network none, so every command and file edit the
agent makes happens in a container on its own copy.

Per session it records the stream-json transcript and: score, turns, tool calls by name, repeated identical tool
calls (stuck loops), files changed (and whether a wrong lead was edited), wall time, and the server-side token counts
(run_report-style speed numbers come from the server log separately).

usage: agentbench.py --base-url http://localhost:8110/v1 --out DIR [--tasks 'multibug,rebin'] [--conc 6]
                     [--max-turns 150] [--budget-s 3600] [--reps 1]
"""
import argparse
import collections
import concurrent.futures as cf
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
IMAGE = "gcc:14"  # python3.13 + gcc + binutils, no network needed (local image)
HERMES = os.environ.get("HERMES_BIN", "hermes")
TOOLSETS = "terminal,file,todo"

CONFIG = """\
model:
  provider: custom
  base_url: "{base_url}"
  default: "{model}"
agent:
  run_budget_seconds: {budget}
  max_turns: {max_turns}
terminal:
  backend: docker
  cwd: /workspace
  timeout: 300
  lifetime_seconds: {lifetime}
  docker_image: "{image}"
  docker_mount_cwd_to_workspace: true
  docker_run_as_host_user: true
  docker_extra_args: ["--network", "none", "--memory", "2g", "--pids-limit", "512"]
"""


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def sandbox(work: Path, cmd: str, extra=(), timeout=900):
    """Run cmd in the sandbox image with work at /workspace (as the host user, no network)."""
    uid = f"{os.getuid()}:{os.getgid()}"
    return sh(["docker", "run", "--rm", "--network", "none", "--memory", "2g", "-u", uid, "-v", f"{work}:/workspace",
               *extra, "-w", "/workspace", IMAGE, "sh", "-c", cmd], timeout=timeout)


def tree_hash(root: Path):
    out = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and not p.name.endswith(".pyc"):
            out[str(p.relative_to(root))] = hashlib.sha1(p.read_bytes()).hexdigest()
    return out


def parse_stream(lines):
    """Tool calls, assistant turns and usage from Hermes stream-json (tolerant of its event shapes)."""
    calls, turns, usage, final = [], 0, {"prompt": 0, "completion": 0, "peak_prompt": 0}, ""
    for l in lines:
        try:
            ev = json.loads(l)
        except ValueError:
            continue
        t = ev.get("type") or ev.get("event") or ""
        blob = json.dumps(ev)
        for tc in ev.get("tool_calls") or (ev.get("message") or {}).get("tool_calls") or []:
            fn = tc.get("function") or tc
            calls.append((fn.get("name", "?"), fn.get("arguments") if isinstance(fn.get("arguments"), str) else json.dumps(fn.get("arguments"), sort_keys=True)))
        if t in ("tool_call", "tool_use", "tool.start", "tool_started"):
            name = ev.get("name") or ev.get("tool") or (ev.get("tool_call") or {}).get("name") or "?"
            args = ev.get("arguments") or ev.get("args") or ev.get("input") or (ev.get("tool_call") or {}).get("arguments")
            calls.append((name, args if isinstance(args, str) else json.dumps(args, sort_keys=True)))
        u = ev.get("usage") or (ev.get("message") or {}).get("usage")
        if isinstance(u, dict):
            pt = int(u.get("prompt_tokens") or u.get("input_tokens") or 0)
            usage["prompt"] += pt
            usage["completion"] += int(u.get("completion_tokens") or u.get("output_tokens") or 0)
            usage["peak_prompt"] = max(usage["peak_prompt"], pt)
        if t == "result" and isinstance(ev.get("tokens"), dict):  # Hermes stream-json totals
            usage["prompt"] = max(usage["prompt"], int(ev["tokens"].get("input") or 0))
            usage["completion"] = max(usage["completion"], int(ev["tokens"].get("output") or 0))
        if t in ("final", "result", "done", "complete") and isinstance(ev.get("content") or ev.get("text") or ev.get("result"), str):
            final = ev.get("content") or ev.get("text") or ev.get("result")
    # model turns ~ runs of consecutive tool_use events (one assistant message each) + the final answer
    kinds = []
    for l in lines:
        try:
            k = json.loads(l).get("type")
        except ValueError:
            continue
        if k in ("tool_use", "text") and (not kinds or kinds[-1] != k):
            kinds.append(k)
    turns = max(turns, len(kinds))
    return calls, turns, usage, final


def stop_home_processes(home: Path):
    """SIGTERM every process of this user whose HERMES_HOME is this session's home (the auto-started gateway)."""
    import signal
    want = f"HERMES_HOME={home}".encode()
    for pid in os.listdir("/proc"):
        if not pid.isdigit() or int(pid) == os.getpid():
            continue
        try:
            with open(f"/proc/{pid}/environ", "rb") as f:
                if want in f.read().split(b"\0"):
                    os.kill(int(pid), signal.SIGTERM)
        except (OSError, PermissionError):
            continue
    time.sleep(1)


def save_session_store(home: Path, rdir: Path):
    """Keep Hermes's session store (the full messages incl. reasoning, tool calls, system prompt) for training data:
    state.db (+ its WAL) copied into the run dir, and the messages exported to messages.jsonl."""
    import sqlite3
    if not (home / "state.db").is_file():
        return
    for suf in ("", "-wal", "-shm"):
        if (home / f"state.db{suf}").is_file():
            shutil.copy(home / f"state.db{suf}", rdir / f"state.db{suf}")
    try:
        con = sqlite3.connect(str(rdir / "state.db"))
        con.row_factory = sqlite3.Row
        with open(rdir / "messages.jsonl", "w") as f:
            for r in con.execute("select * from system_prompts"):
                print(json.dumps({"kind": "system_prompt", **dict(r)}), file=f)
            for r in con.execute("select * from messages order by id"):
                print(json.dumps({"kind": "message", **{k: r[k] for k in r.keys()}}, default=str), file=f)
        con.close()
    except Exception as e:  # the copied db is kept either way
        (rdir / "messages.export-error.txt").write_text(str(e))


def run_one(task: Path, a, out: Path, rep: int, lock):
    tid = task.name
    meta = json.loads((task / "meta.json").read_text()) if (task / "meta.json").is_file() else {}
    rdir = out / f"{tid}-r{rep}"
    rdir.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix=f"agentbench-{tid}-"))
    home = Path(tempfile.mkdtemp(prefix="agentbench-home-"))
    from capture import Capture
    cap = Capture(a.base_url, rdir / "requests.jsonl")  # records exactly what the server receives and returns
    try:
        shutil.copytree(task / "repo", work, dirs_exist_ok=True)
        if (task / "setup.sh").is_file():
            shutil.copy(task / "setup.sh", work / ".setup.sh")
            r = sandbox(work, "sh .setup.sh && rm -f .setup.sh")
            if r.returncode != 0:
                raise RuntimeError(f"setup failed: {r.stderr[-500:]}")
        before = tree_hash(work)
        (home / "config.yaml").write_text(CONFIG.format(base_url=cap.url, model=a.model, image=IMAGE, lifetime=a.budget_s + 600, budget=a.budget_s, max_turns=a.max_turns))
        env = dict(os.environ, HERMES_HOME=str(home), OPENAI_API_KEY="none", NO_COLOR="1")
        cmd = [HERMES, "chat", "-Q", "--query-file", str(task / "prompt.md"), "--format", "stream-json",
               "--max-turns", str(a.max_turns), "--yolo", "-t", TOOLSETS,
               "--base-url", cap.url, "--api-key", "none", "-m", a.model]
        t0 = time.time()
        with open(rdir / "transcript.jsonl", "w") as fo, open(rdir / "stderr.txt", "w") as fe:
            p = subprocess.run(cmd, cwd=work, env=env, stdout=fo, stderr=fe, timeout=a.budget_s + 900)
        wall = time.time() - t0
        save_session_store(home, rdir)
        lines = (rdir / "transcript.jsonl").read_text(errors="replace").splitlines()
        calls, turns, usage, final = parse_stream(lines)
        after = tree_hash(work)
        changed = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
        (work / ".hermes_final.md").write_text(final or "")  # the agent's final message, for answer-graded tasks
        if (task / "check" / "host_check.py").is_file():  # a trusted grader that needs the host (it sandboxes code itself)
            chk = sh([sys.executable, str(task / "check" / "host_check.py"), str(work)], timeout=1800)
        else:
            chk = sandbox(work, "python3 /check/check.py /workspace", extra=["-v", f"{task / 'check'}:/check:ro"])
        try:
            res = json.loads(chk.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            res = {"score": 0.0, "notes": f"checker failed: {chk.stderr[-400:]}"}
        reps = collections.Counter(calls)
        row = {
            "task": tid, "rep": rep, "category": meta.get("category", "?"), "score": float(res.get("score", 0)),
            "notes": res.get("notes", ""), "exit": p.returncode, "wall_s": round(wall, 1),
            "turns": turns, "tool_calls": len(calls), "tools": dict(collections.Counter(n for n, _ in calls)),
            "repeated_calls": sum(c - 1 for c in reps.values() if c > 1), "max_same_call": max(reps.values(), default=0),
            "files_changed": changed, "wrong_lead_edited": sorted(set(changed) & set(meta.get("wrong_lead", []))),
            "prompt_tokens": usage["prompt"], "completion_tokens": usage["completion"], "peak_prompt_tokens": usage["peak_prompt"],
            "final_chars": len(final),
            "checker": res,  # the full ground-truth grading
        }
        reqs = []
        if (rdir / "requests.jsonl").is_file():
            reqs = [json.loads(l) for l in (rdir / "requests.jsonl").read_text().splitlines() if l.strip()]
        main_calls = [q for q in reqs if (q.get("request") or {}).get("tools")]
        model_s = sum((q["t_end"] - q["t_start"]) for q in main_calls)
        row.update({
            "model_calls": len(main_calls), "aux_calls": len(reqs) - len(main_calls),
            "compactions": sum(bool(q.get("compaction")) for q in main_calls),
            "model_time_s": round(model_s, 1), "other_time_s": round(wall - model_s, 1),  # other = tools + harness
            "peak_messages": max((q.get("n_messages", 0) for q in main_calls), default=0),
            "sampling": {k: (main_calls[0]["request"].get(k) if main_calls else None)
                         for k in ("temperature", "top_p", "top_k", "min_p", "presence_penalty", "seed", "max_tokens",
                                   "chat_template_kwargs", "reasoning_effort")},
            "reasoning_chars": sum(len((q.get("response") or {}).get("reasoning") or "") for q in main_calls),
        })
        if meta.get("leads"):  # hypothesis tracking on misleading-lead tasks (leads.py)
            import leads
            row["leads"] = leads.analyse(lines, meta["leads"])
        (rdir / "result.json").write_text(json.dumps(row, indent=1))
        shutil.make_archive(str(rdir / "workspace"), "gztar", work)
    except Exception as e:  # recorded, not fatal
        row = {"task": tid, "rep": rep, "category": meta.get("category", "?"), "score": 0.0, "error": str(e)[:400]}
    finally:
        cap.close()
        stop_home_processes(home)  # Hermes auto-starts a gateway per home that outlives the CLI
        # Hermes keeps its sandbox containers alive for lifetime_seconds; remove every container using this workspace
        ids = sh(["docker", "ps", "-aq", "--filter", f"volume={work}"]).stdout.split()
        if ids:
            sh(["docker", "rm", "-f", *ids])
        shutil.rmtree(work, ignore_errors=True)
        shutil.rmtree(home, ignore_errors=True)
        if home.exists():  # the docker sandbox leaves dirs the host user cannot delete: remove them as root in a container
            sh(["docker", "run", "--rm", "--network", "none", "-v", f"{home}:/h", IMAGE, "rm", "-rf", "/h/sandboxes"])
            shutil.rmtree(home, ignore_errors=True)
    with lock:
        with open(out / "results.jsonl", "a") as f:
            f.write(json.dumps(row) + "\n")
        print(f"[{time.strftime('%H:%M:%S')}] {tid} r{rep} score={row['score']:.2f} turns={row.get('turns')} "
              f"calls={row.get('tool_calls')} repeated={row.get('repeated_calls')} wall={row.get('wall_s')}s "
              f"{('ERR ' + row['error']) if 'error' in row else ''}", flush=True)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="http://localhost:8110/v1")
    ap.add_argument("--model", default=None, help="default: first id from /v1/models")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tasks", default="*", help="comma list of task ids (default all)")
    ap.add_argument("--task-dir", default=str(HERE / "tasks"), help="tasks (default) or tasks_lb (loopbench as agent tasks)")
    ap.add_argument("--conc", type=int, default=6)
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--max-turns", type=int, default=150)
    ap.add_argument("--budget-s", type=int, default=3600)
    a = ap.parse_args()
    if not a.model:
        a.model = json.loads(urllib.request.urlopen(a.base_url.rstrip("/") + "/models", timeout=30).read())["data"][0]["id"]
    tdir = Path(a.task_dir)
    want = None if a.tasks == "*" else set(a.tasks.split(","))
    tasks = [p for p in sorted(tdir.iterdir()) if p.is_dir() and (want is None or p.name in want)]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "meta.json").write_text(json.dumps({"base_url": a.base_url, "model": a.model, "tasks": [t.name for t in tasks],
                                               "conc": a.conc, "reps": a.reps, "max_turns": a.max_turns, "budget_s": a.budget_s,
                                               "started": time.strftime("%Y-%m-%d %H:%M:%S")}, indent=1))
    lock = threading.Lock()
    jobs = [(t, r) for r in range(a.reps) for t in tasks]
    with cf.ThreadPoolExecutor(a.conc) as ex:
        rows = list(ex.map(lambda tr: run_one(tr[0], a, out, tr[1], lock), jobs))
    n = len(rows)
    print(f"\nagentbench {a.model}: {n} sessions, score {sum(r['score'] for r in rows) / max(1, n):.3f}, "
          f"mean wall {sum(r.get('wall_s', 0) for r in rows) / max(1, n):.0f} s, "
          f"mean tool calls {sum(r.get('tool_calls', 0) for r in rows) / max(1, n):.1f}, "
          f"repeated calls {sum(r.get('repeated_calls', 0) for r in rows)}")


if __name__ == "__main__":
    main()
