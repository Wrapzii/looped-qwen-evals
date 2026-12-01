# looped-qwen-evals

Benchmarks, graders and verification scripts from evaluating a **looped (recurrent-depth) Qwen3.8-27B**
against the standard model, for single-shot reasoning and long agentic sessions.

**The tests: [`agentbench/tasks_lb/`](agentbench/tasks_lb).** The 55 combined tests are the loopbench problems,
each run as a full agent session with a sandbox. Each test folder holds:
- `prompt.md`: the task
- `check/host_check.py`: its grader, which calls loopbench's hidden graders
- `meta.json`

Validate them with `python3 agentbench/validate_lb.py`: every reference answer must score 1.0 and every known-wrong
answer less (55/55 pass). The 6 standalone agent tasks are in [`agentbench/tasks/`](agentbench/tasks), validated by
`python3 agentbench/validate.py`.

**Results and analysis: [FINDINGS.md](FINDINGS.md).**

**Published results: [`results/RESULTS.md`](results/RESULTS.md) and
[`results/RESULTS.xlsx`](results/RESULTS.xlsx).** These files are generated from the per-configuration folders
and rebuilt automatically whenever results are added:
- To view on GitHub, use `RESULTS.md` or the CSV tables in [`results/tables/`](results/tables). GitHub shows them as
  searchable tables.
- GitHub can't preview `.xlsx` files, so download the spreadsheet and open it in Excel, LibreOffice or Google
  Sheets. It has:
- one summary sheet per benchmark
- a per-task sheet (tasks × configurations, colour-coded 0 to 1)
- a per-session sheet for the agent benchmarks

To compare a run locally without submitting it:

```bash
python3 results/leaderboard.py --lb runs/my-model --per-task     # your loopbench run beside the published ones
python3 results/leaderboard.py --ab runs/ab-my-model             # your agentbench run
```

## Submitting results

1. Run a benchmark (see [Running](#running)). The runner writes `results.jsonl` in your run directory.
2. Add a folder `results/<benchmark>/<config-name>/`, where `<benchmark>` is `loopbench`, `agentbench` or
   `combined` (the 55 agent tests in `agentbench/tasks_lb`). Put two files in it:
   - `results.jsonl`, copied unchanged from your run
   - `meta.json`, for example:
     ```json
     {
      "name": "my-model-T1",
      "model": "Org/Model-27B",
      "quantization": "bf16",
      "loop": "none",
      "description": "one line: what this configuration is",
      "settings": {"max_tokens": 32768, "concurrency": 6, "temperature": 0.0},
      "engine": "vLLM 0.x",
      "hardware": "1x H100",
      "date": "2026-12-01",
      "submitted_by": "your GitHub handle"
     }
     ```
     `name` must equal the folder name. `model`, `description`, `settings`, `date` and `submitted_by` are required.
   - Optional, for `loopbench`: an `answers/` folder with each task's final answer as `<task>.md`, so the scores can
     be re-graded.
3. Run `python3 results/build.py --check` (it needs `pip install openpyxl` only for building, not for checking).
   Then open a pull request.

The pull-request check validates every folder: required fields, known task names, and scores between 0 and 1. It
attaches a preview of the rebuilt spreadsheet. After merging, the tables on main are rebuilt and committed
automatically. Don't edit `RESULTS.md` or `RESULTS.xlsx` by hand.

Scores are self-reported. Submissions that include `answers/` can be re-graded with loopbench's graders.

The looped adapter is Looped-Qwen3.8-27B (v3.1) by Jason Titus. Here it is applied to Swift-1.5 (Qwen3.8-27B) and
served by a custom inference engine. This repository contains only the evaluation side: tasks, graders, harnesses
and analysis. It contains no model weights and no engine code.

## Layout

| Path | What it is |
|---|---|
| `FINDINGS.md` | All results, findings and caveats |
| `loopbench/` | 55-task single-shot benchmark: tasks, hidden graders, task generators, runner |
| `agentbench/` | Long agentic sessions with the real Hermes agent in a Docker sandbox: harness, 6 tasks with hidden checkers and reference solutions, request capture, analysis |
| `analysis/` | Report scripts used for the numbers in FINDINGS.md |
| `reference/` | PyTorch reference of the looped forward pass, its tests, and the adapter fold used to check the engine port |

## How things are judged

### loopbench (`loopbench/`)

Every task has a `prompt.md` and a hidden spec (`hidden/spec.json`, plus hidden tests where relevant). The graders
are in `loopbench/lib/graders.py` and `loopbench/lib/lbcommon.py`.

| Category | Tasks | Grading |
|---|---|---|
| `code` | 18 | The model's code (from the final answer) runs in a Docker sandbox against hidden unit tests; score = fraction passed |
| `reasoning` | 15 | Exact answers in a JSON block, each part compared to the expected value (exact, numeric tolerance, or set match) |
| `reverse` | 17 | Given x86-64 assembly. Either JSON answers, or (8 tasks) a **reconstructed Python function** run on 24–26 hidden inputs (70% of the score) **plus** two hand-computed example values (30%) |
| `w2s` | 5 | Weak-to-strong tasks: hidden tests / exact answers as above |

Further details:
- **Cut-off answers:** if a generation is cut off at the token cap, the reasoning text is also graded and that
  credit is halved (`grade_full`), since the answer was never delivered.
- **Grader check:** every task ships `ref/answer.md` (must score 1.0) and `ref/wrong.md` (must score lower);
  `verify_refs.py` checks this for all tasks.
- **Rebuilding the tasks:** `build/build_*.py` regenerates them. The reverse-engineering tasks are compiled with
  gcc and disassembled with objdump.

`analysis/rev_breakdown.py` re-grades saved answers and splits the reverse score into **function correctness**
(comprehension) and **manual computation** (arithmetic). Answers cut off at the cap count as not delivered.
`analysis/hard_outcomes.py` classifies each task as solved, wrong or partial, **stuck repeating** (≥ 20% of the last
20k characters repeated), or out of budget.

### agentbench (`agentbench/`)

A real Hermes agent session per task:
- **Sandbox:** a throwaway `HERMES_HOME` (nothing shared with a real profile). The Docker terminal and file backend
  has `--network none` and runs as a non-root user.
- **Limits:** up to 150 turns and 1 hour per session.

**Grading:** after the session, each task's hidden `check/check.py` runs in a fresh container on the final
workspace and prints a JSON score.

| Task | Checker |
|---|---|
| `multibug` | One point per planted bug (hidden behaviour tests) plus the visible suite |
| `wronglead` | Parser fixes on fresh inputs, end-to-end CSV on the task data and on a hidden dataset; records whether the (correct) exporter was edited |
| `rebin` | The Python reimplementation vs a reference on 314 inputs. The binary is **hidden during grading**, so a solution cannot call it |
| `redec` | 71 round-trips through the reference encoder plus 13 corrupted blobs that must raise `ValueError`. Only corruptions the format can detect are used. The binary is hidden during grading |
| `biglog` | 7 exact answers vs answers computed from the regenerated log |
| `confy` | 22 hidden spec tests (includes, interpolation, cycles, error messages) |

**Task validation:** `validate.py` proves each task is gradeable. The untouched repo must score below 1, and the
reference solution (`solution/apply.py`) exactly 1.0. The `rebin`/`redec` references are also checked against the
real compiled binary.

**What each session saves** (in its run directory):
- `transcript.jsonl`: Hermes's event stream
- `requests.jsonl`: written by the recording proxy (`capture.py`). It holds the exact request body the server
  received for every model call (messages after any compaction, tools, sampling parameters), the full response
  (content, **reasoning**, tool calls, usage), timestamps and compaction flags
- `messages.jsonl` + `state.db`: Hermes's own session store
- `workspace.tar.gz`: the final files
- `result.json`, with:
  - the score and the full checker output
  - tool calls and repeated calls
  - model time vs tool time
  - tokens
  - sampling parameters
  - hypothesis tracking (`leads.py`, for `wronglead`)

**Analysis scripts:**
- `compare.py`: side-by-side runs.
- `leads.py`: for misleading-lead tasks, it records time and calls until the agent first touches the real cause,
  calls spent on the wrong hypothesis, returns to it after the cause is found (parallel calls count as one step),
  and whether the final answer explicitly rules it out. It's keyword-based, so confirm by reading transcripts.

**Combined benchmark:** `make_lb_tasks.py` turns all 55 loopbench tasks into agentbench tasks. Each is the same
problem solved as a Hermes session with tools, graded by loopbench's own grader (`check/host_check.py`) on
`/workspace/ANSWER.md`, or on the agent's final message if that file is missing.

### Engine-port verification (`reference/`)

- `looped_ref.py`: a PyTorch reference of the looped forward pass (prelude / repeated core / coda, workspace entry,
  cross-pass mixer, per-pass LoRA, LoopCD, optional layer repetition).
- `test_ref_small.py`: checks it on small random models. T = 1 must match the plain model exactly; zero-adapter
  T = 2/3 must match a model with the core layers literally duplicated; the KV/state cache must agree with a full
  recompute.
- `adapter_fold.py`: folds the released adapter for a fixed T into PEFT LoRA plus loop tensors for the engine. It
  has experiment knobs (LoopCD ω including negative blends, per-component LoRA scales, mixer strength). Every
  experimental fold was checked tensor by tensor against the default fold.

The engine's own kernel tests (GPU vs host, fused vs per-module LoRA) are not included here.

## Running

Requirements: Python 3.10+, Docker (a local `gcc:14` image is used as the sandbox), and an OpenAI-compatible
server.

```bash
# loopbench: 6 concurrent streams, 32k cap
python3 loopbench/run.py --base-url http://localhost:8000/v1 --out runs/my-model --concurrency 6 --max-tokens 32768 --timeout 1800
python3 loopbench/verify_refs.py                      # graders accept the references, reject the wrong answers

# agentbench: needs the Hermes agent CLI (HERMES_BIN, default `hermes`)
python3 agentbench/validate.py                        # every task: untouched < 1, reference solution = 1
python3 agentbench/agentbench.py --base-url http://localhost:8000/v1 --out runs/ab-my-model --conc 6

# combined: the 55 tests in agentbench/tasks_lb (regenerate with make_lb_tasks.py if loopbench changes)
python3 agentbench/validate_lb.py                     # reference answer = 1.0, wrong answer < 1.0, for all 55
python3 agentbench/agentbench.py --base-url http://localhost:8000/v1 --out runs/ab-lb --task-dir agentbench/tasks_lb

# analysis
python3 analysis/rev_breakdown.py --per-task "A=runs/a" "B=runs/b"
python3 analysis/hard_outcomes.py runs/a --vs "B=runs/b"
python3 agentbench/compare.py "A=runs/ab-a" "B=runs/ab-b"
```

`analysis/run_report.py` and `prefill_bench.py` read per-request timing lines (`REQ_DONE …`) from the custom
engine's log (`XEN_SERVER_LOG`), so they are specific to that engine.

## Caveats

- **Hidden tests are public now.** Publishing the hidden tests and reference answers means a model trained on this
  repository could memorise them. Treat future results on these exact tasks with that in mind.
- **Single runs.** Most numbers in FINDINGS.md come from single runs; see its caveats section.
