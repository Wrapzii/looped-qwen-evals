# Looped Qwen on Swift: tests and findings

*Status as of 2026-12-01, 02:30 UTC. Work in progress: several runs are still queued (see the end).*

## 1. What was tested

**Model.** Swift-1.5 (Qwen3.8-27B, uncensored, with a Hermes-agent LoRA), GPTQ int4, served by our own inference
engine (Xenithium) on 2× Intel Arc Pro B60 with DSpine speculative decoding.

**Looped architecture.** The released Looped-Qwen3.8-27B adapter (v3.1, `ckpt_200`, "gated workspace") was
ported to our engine:

- **Prelude** (layers 0–23) runs once. **Core** (layers 24–39) runs **T** times. **Coda** (layers 40–63) runs once.
- Before each extra core pass, a gated **workspace entry** blends the previous pass's output with the prelude's
  output (the anchor). A per-layer **cross-pass mixer** in the core injects a low-rank signal from the previous
  pass.
- **LoRA (rank 16):** on the second and later core passes, and on coda layers 40–51. The first core pass is the
  plain base model.
- **LoopCD** (optional, after the last pass): `h = h_T + ω·(h_T − h_{T−1})`, RMS-matched.
  - ω > 0 extrapolates past the last pass.
  - ω < 0 blends back toward the previous pass: `(1−α)·h_T + α·h_{T−1}` with α = −ω.
- **T = 1** is the unmodified Swift model. "T2" means two core passes, i.e. 80 effective layers instead of 64.

Every configuration was checked for numerical correctness before benchmarking. Unit tests compare the GPU kernels
against host references, and a PyTorch reference model checks the full looped forward pass.

**Other configurations tried:**

- **RYS:** repeat layers 16–19 once more before the core, untrained.
- **T = 3:** three core passes.
- **Several LoopCD strengths.**
- **Stock Qwen3.8-27B:** for comparison, early on.

## 2. Benchmarks

| Benchmark | What it is | Size |
|---|---|---|
| **loopbench** | Our single-shot benchmark: code changes against hidden tests, reasoning puzzles, reverse-engineering x86 assembly into Python, and "w2s" (weak-to-strong) tasks. 6 concurrent streams. 32k-token cap unless noted | 55 tasks (code 18, reasoning 15, reverse 17, w2s 5) |
| **Knowledge** | MMLU-Pro sample and TriviaQA sample, thinking on and off | 280 + 300 questions |
| **Hard tasks at 128k** | The 9 loopbench tasks that both non-looped models failed at 32k, rerun with a 131k-token cap | 9 tasks |
| **agentbench** | Real Hermes agent sessions in a Docker sandbox (no network, throwaway agent state), up to 150 turns / 1 hour, graded by hidden checkers | 6 tasks |
| **Combined** (queued) | Every loopbench task as a full Hermes agent session with tools, graded by loopbench's own graders | 55 tasks; a 19-task subset first |

The agentbench tasks:

| Task | What the agent must do |
|---|---|
| `multibug` | Fix 4 bugs spread across a package, where the docstrings are the spec |
| `wronglead` | A bug report blames the CSV exporter; the real bugs are in the parser. Editing the exporter is recorded |
| `rebin` | Reimplement a stripped binary's function in Python, exactly |
| `redec` | Reverse a stripped encoder and write its decoder, including rejecting corrupted input |
| `biglog` | Answer 7 exact questions about a 358 KB log with traps (malformed lines, multi-line tracebacks, field order) |
| `confy` | Implement a config-file spec (includes, interpolation, cycle detection), graded by 22 hidden edge-case tests |

Each agentbench task was validated before use: the untouched repo scores 0, and a reference solution scores 1.0 in
the sandbox.

## 3. Results

### 3.1 Knowledge (accuracy / mean completion tokens)

| Config | MMLU-Pro, thinking | MMLU-Pro, no thinking | TriviaQA, thinking | TriviaQA, no thinking |
|---|---|---|---|---|
| Swift T1 | 0.746 / 1707 (8k cap, 9% cut) | 0.793 / 932 | 0.672 | 0.610 |
| Swift T2 | 0.775 / 987 | 0.782 / 588 | 0.650 | 0.643 |
| Swift T2 + LoopCD 0.15 | 0.764 / 1049 | – | 0.647 | – |
| Swift T3 + LoopCD 0.15 | 0.754 / 1052 | 0.771 / 680 | 0.663 | 0.620 |
| Stock Qwen T1 | 0.786 / 4507 | 0.743 (2k cap, 11% cut) | 0.650 | 0.627 |
| Stock Qwen T2 | 0.746 / 1331 | 0.757 (5% cut) | 0.663 | 0.637 |

The loop roughly halves the tokens per answer at similar accuracy. Thinking doesn't help Swift on MMLU-Pro; it
helps recall at T1 by about 6 points.

### 3.2 loopbench (55 tasks, 32k cap)

| Config | Score | Code | Reasoning | Reverse | W2S | Mean tokens | Decode tok/s | Tokens / step | s / task |
|---|---|---|---|---|---|---|---|---|---|
| Swift T1 | 0.719 | 0.75 | 0.78 | 0.58 | 0.90 | 17,071 | – | – | – |
| Swift T2 | 0.716 | 0.86 | 0.80 | 0.51 | 0.64 | 7,658 | – | – | – |
| **Swift T2 + LoopCD 0.15** | **0.766** | 0.80 | 0.92 | 0.53 | 1.00 | 6,693 | 67.5 | 4.40 | 98 |
| Swift T2 + LoopCD 0.10 | 0.760 | 0.84 | 0.78 | **0.63** | 0.85 | 6,810 | 67.5 | 4.40 | 99 |
| Swift T2 + LoopCD 0.05 | 0.742 | 0.85 | 0.88 | 0.50 | 0.76 | **6,545** | 67.1 | 4.40 | 97 |
| Swift T2 + LoopCD 0.25 | 0.717 | – | – | – | – | 7,475 | – | – | – |
| Swift T3 + LoopCD 0.15 | 0.732 | 0.81 | 0.74 | 0.61 | 0.83 | 7,477 | 55.6 | – | 133 |
| Swift T3 (no LoopCD) | 0.735 | 0.83 | **0.95** | 0.47 | 0.64 | 6,715 | 55.3 | 4.43 | 122 |
| Swift T2 + RYS 16–19 | 0.697 | 0.87 | 0.78 | 0.49 | 0.54 | 7,692 | 65.5 | 4.45 | 118 |
| Swift T2 + LoopCD 0.15 + RYS 16–19 | 0.676 | 0.89 | 0.81 | 0.37 | 0.54 | 8,116 | 63.5 | 4.35 | 130 |
| Stock Qwen T1 | 0.645 | – | – | – | – | 20,947 | 73.2 | 3.59 | 298 |
| Stock Qwen T2 (stopped at 51 tasks) | 0.757 | – | – | – | – | 8,280 | – | – | – |

Notes:

- Swift T1 and T2 combine a 12k-cap run with 32k reruns of the tasks that were cut off.
- W2S has only 5 tasks, so one task moves that column by 20 points.
- Speed is per stream with 6 streams at once. Tokens per step counts the drafted tokens accepted per decode step.

**On loopbench, the looped model uses 2.2–2.6× fewer tokens than T1 at equal or better accuracy.** That's the
headline efficiency result. Repeating layers 16–19 (RYS) hurt and was dropped.

### 3.3 LoopCD strength (ω) sweep, Swift T2

The 10 tasks where LoopCD 0.15 changed the outcome versus plain T2:

| Task | T2 | ω 0.05 | ω 0.10 | ω 0.15 |
|---|---|---|---|---|
| code-09 | 1.00 | 1.00 | 0.92 | 0.15 |
| rev-07 | 1.00 | 1.00 | 1.00 | 0.09 |
| rev-08 | 0.70 | 0.70 | 0.03 | 0.03 |
| rev-14 | 0.00 | 1.00 | 1.00 | 1.00 |
| w2s-04 | 0.00 | 1.00 | 1.00 | 1.00 |
| rsn-10 | 0.67 | 1.00 | 0.67 | 1.00 |
| rev-09 | 0.29 | 0.71 | 0.57 | 0.86 |
| rsn-06 | 0.43 | 0.43 | 0.43 | 1.00 |
| w2s-05 | 0.18 | 0.17 | 0.25 | 1.00 |
| rev-05 | 0.02 | 0.00 | 0.07 | 0.85 |

- **ω 0.15** turns 7 failures into passes and breaks 3 tasks that plain T2 solved. That's roughly the 3:1 ratio the
  original author reported.
- **ω 0.05**, on these 10 tasks, loses none of T2's solves and gains 3–4.

What the transcripts show for the ω 0.15 regressions:

- **rev-07: a confident misreading.** It thought *longer*, but committed to a wrong reading of the assembly: it
  negated the wrong element and dropped a clamp.
- **rev-08: a premature stop.** It used 288 tokens, against 26,886 for plain T2. It recognised "FNV-1a", wrote the
  textbook version without the binary's extra rotate, and guessed the outputs.

Stronger extrapolation makes the model more decisive. That cuts wandering on most tasks and skips verification on
careful bit-level ones. This matches the original author's observation that the adapter compresses reasoning too
aggressively, which v3.1 was trained to counteract.

### 3.4 Reverse-engineering, split into comprehension and arithmetic

On 8 of the 17 reverse tasks, the grader scores two parts separately. **Function correctness (70%)** runs the
model's reconstructed Python function on hidden inputs. **Manual computation (30%)** checks two example values
the model computed by hand, without running any code. The two can be separated:

| Config | Function correctness | Perfectly reconstructed | Manual computation | Answers cut at cap |
|---|---|---|---|---|
| T1 (32k) | 0.39 | 3/8 | 0.38 | 3 |
| T1 (128k, 3 hard tasks) | 0.67 | 2/3 | 0.33 | 1 |
| **T2** | **0.63** | **5/8** | 0.50 | 2 |
| T2 + LoopCD 0.05 | **0.65** | 5/8 | 0.48 | 0 |
| T2 + LoopCD 0.10 | 0.64 | 5/8 | **0.58** | 1 |
| T2 + LoopCD 0.15 | 0.53 | 4/8 | 0.38 | 1 |
| T2 + LoopCD 0.25 | 0.54 | 4/8 | 0.44 | 0 |
| T3 | 0.53 | 4/8 | 0.31 | 0 |
| T3 + LoopCD 0.15 | 0.45 | 3/8 | 0.31 | 1 |

Counting only the answers each configuration actually delivered (not cut at the cap):

| Config | Function correctness |
|---|---|
| T1 | 0.62 (5 answers) |
| T2 | 0.85 (6 answers) |
| T2 + LoopCD 0.15 | 0.60 |
| T3 | 0.53 |

Takeaways:

- **Plain T2 and small-ω LoopCD reconstruct functions best.** LoopCD 0.15 costs comprehension specifically.
- **Manual arithmetic is weak in every configuration** (0.31–0.58).
- Two "0.85" scores turned out to be a fully correct function plus one hand-arithmetic slip.
- **Caveat:** per-task results flip between 0 and 1 across configurations on about half the tasks, so single runs
  are noisy.

### 3.5 Does the loop raise the ceiling? Swift T1 with a 128k budget on the 9 hard tasks

| Task | T1 at 128k | Tokens used | T1 32k | T2 | T2 + CD 0.15 | T3 |
|---|---|---|---|---|---|---|
| code-01 | solved 1.00 | 50,384 | 0.00 | 1.00 | 1.00 | 1.00 |
| rsn-09 | solved 1.00 | 19,080 | 0.00 | 1.00 | 1.00 | 1.00 |
| rsn-02 | solved 1.00 | 60,609 | 0.00 | 0.00 | 0.00 | 1.00 |
| rev-07 | solved 0.85 | 8,877 | 0.19 | 1.00 | 0.09 | 0.06 |
| rev-08 | solved 0.85 | 126,998 | 0.00 | 0.70 | 0.03 | 0.70 |
| code-03 | partial 0.69 | 42,634 | 0.00 | 0.12 | 0.19 | 0.31 |
| code-12 | **stuck repeating** 0.50 | 131,072 (cap) | 0.00 | 0.90 | 0.90 | 0.90 |
| rev-04 | **stuck repeating** 0.00 | 131,072 (cap) | 0.00 | 0.00 | 0.00 | 0.00 |
| rev-16 | out of budget 0.00 | 131,072 (cap) | 0.00 | 0.00 | 0.00 | 0.00 |

"Stuck repeating" means 98–99% of the last 20k characters were repeated text.

- **No task here is solved only by the loop.** Given enough tokens, T1 solves 5 of the 9.
- **The loop's advantage is efficiency, not a higher ceiling.** One exception: the loop avoids T1's degenerate
  repetition loop on code-12.
- T2 at 128k has not been run, so these two aren't compared at equal budget.

### 3.6 Agentic sessions (real Hermes agent, 6 tasks, one run each)

| Task | T1 calls / time / tokens | T2 calls / time / tokens | T2 + LoopCD 0.15 |
|---|---|---|---|
| wronglead | 8 / 1.5 min / 2.5k | 10 / 2.2 min / 2.8k | 9 calls, 2.2 min |
| multibug | 11 / 1.8 min / 3.4k | 14 / 2.8 min / 4.9k | 13 calls, 3.6 min |
| biglog | 14 / 2.7 min / 5.4k | 6 / 3.2 min / 5.2k | 10 calls, 3.3 min |
| confy | 13 / 4.0 min / 10.9k | 11 / 4.6 min / 8.9k | 15 calls, 5.9 min |
| rebin | 12 / 4.9 min / 9.4k | **92 / 37 min / 127k** | 10 calls, 7.1 min |
| redec | 9 / 6.2 min / 27k | **27 / 17.8 min / 70k** | **107 calls, 53 min, score 0.64** |

| Config | Score | Mean calls | Mean time | Total tokens | Repeated tool calls |
|---|---|---|---|---|---|
| Swift T1 | 1.00 | 11.2 | 3.5 min | 59k | 0 |
| Swift T2 | 1.00 | 26.7 | 11.3 min | 219k | 3 |
| Swift T2 + LoopCD 0.15 | 0.94 | 27.3 | 12.5 min | 305k | 10 |

What happened:

- **The four simpler tasks are equivalent across all three configurations.** Swift T1 solves the whole suite in a
  few minutes per task, so the suite is too easy to separate configurations.
- **Strategy differences show up on the reverse-engineering tasks.** T1 read the disassembly and finished in about
  10 calls.
  - **T2 on `rebin`** skimmed the disassembly once, then spent 92 calls fitting black-box hypotheses to the binary's
    outputs before reaching the right answer.
  - **T2 + LoopCD 0.15 on `redec`** built a **confidently wrong model** of the file format: "padding bytes every 128
    bytes", which were actually segment headers. It validated that model only on inputs it happened to satisfy,
    declared *"All 596/596 round-trips pass"*, and failed 32 of 71 hidden round-trips.
- **In agent mode the loop's token savings reversed on these tasks:** 3.7× T1's tokens for T2, 5.2× for
  T2 + LoopCD 0.15.
- **Hand review of `wronglead`, T1:** genuine self-correction. It read the whole small project in one batch, stated
  up front that both bugs were in the parser "(not the exporter as the junior dev suspected)", verified the fix
  against the accountant's figures, and never touched the exporter. The task is too easy to separate
  configurations.

**Reruns:** 3 more runs each of `rebin` and `redec`, for both T1 and T2. That makes 4 sessions per task, so 8
reverse-engineering sessions per configuration.

| Task | Config | Original run | Reruns |
|---|---|---|---|
| rebin | T1 | 12 calls, 4.9 min | 10 / 4.1 min; 14 / 6.4 min; 22 / 8.4 min |
| rebin | T2 | 92 calls, 37 min | 11 / 8.9 min; 14 / 12.9 min; **119 / 50 min, score 0.35** |
| redec | T1 | 9 calls, 6.2 min | 14 / 9.0 min; 14 / 9.1 min; 18 / 10.8 min (score 0.95) |
| redec | T2 | 27 calls, 17.8 min | 14 / 13.1 min; 17 / 19.4 min; **66 / 44 min (9 repeated calls)** |

| Config (8 sessions) | Mean score | Median time | Worst time | Calls (range) | Sessions over 30 min |
|---|---|---|---|---|---|
| **T1** | **0.99** | **7.4 min** | **10.8 min** | 9–22 | **0** |
| T2 | 0.92 | 18.6 min | 50.4 min | 11–119 | 3 |

- **T1 never went off track.** Every session finished within 11 minutes and 22 calls. Its one imperfect score
  (0.95) was a small miss, not a detour.
- **T2 goes long in about 3 of 8 sessions:** 66–119 calls and 37–50 minutes. In those sessions it probed the binary
  as a black box instead of reading the disassembly, and one session ended with a wrong answer (0.35).
- **Even T2's good sessions are slower:** its best session (8.9 min) is slower than T1's median.

On these agentic reverse-engineering tasks, the loop's token savings from single-shot benchmarks reverse. **T2's
problem is the long tail of detours**, which is exactly the failure the component tests are meant to isolate.

Recorded timing shows that almost all session time is the model generating (500–1,100 s per session); tool
execution takes about 30 s. Long sessions are about how much the model thinks, not about tool execution.

### 3.7 Speed

**Prefill**, single request, fresh prompt (tokens/s):

| Prompt length | Stock T1 | Loop T2, LoRA skipped | Loop T2 |
|---|---|---|---|
| ~4k | 3,326 | 1,951 | 1,828 |
| ~16k | 3,012 | 1,815 | 1,704 |
| ~64k | 2,768 | 1,688 | 1,593 |

The LoRA costs about 6%. The loop's prefill takes about 1.7× stock's time per token, where 80/64 layers would
predict 1.25×, so there is an unexplained overhead worth profiling later. Prefill is not the current priority.

**Decode:** a loop step costs 1.33× a stock step, against 1.25× from the layer count. The loop's own kernels add only
about 6%. Higher draft acceptance (4.40 vs 3.59 tokens per step, with the drafter *not* retrained) recovers most of
the gap: 67.5 vs 73.2 tok/s per stream at 6 streams.

**KV capacity:** the loop's extra attention layers reduce the KV pool from 819k tokens (production) to about 600k
(T2), 560k (T2 + RYS) and 460k (T3).

## 4. Main findings so far

1. **Efficiency is real.** On single-shot problems the looped model reaches equal or better accuracy with 2–2.6×
   fewer tokens (loopbench, MMLU-Pro).
2. **The ceiling is not higher.** Swift T1 with 128k tokens solves the hard tasks the loop solves, with one
   exception (a repetition loop the loop avoids).
3. **LoopCD trades careful analysis for decisiveness.** Small ω (0.05) looks like nearly a free win; 0.15 breaks
   bit-level verification tasks.
4. **Comprehension and arithmetic are separate skills.** Plain T2 / small-ω LoopCD reconstruct functions best;
   everyone is weak at hand arithmetic.
5. **Agent mode exposes a strategy weakness in the looped configurations.** It shows up on reverse-engineering:
   black-box probing instead of reading the code, and a confidently wrong model declared correct. Over 8 sessions
   each, T1 had median 7.4 min / worst 10.8 min and never went long. T2 had median 18.6 min / worst 50 min, and 3 of 8
   sessions turned into 66–119-call detours.
6. **Extra recurrence depth (T3) helps abstract reasoning (0.95) but not reverse-engineering.**

## 5. Caveats

- **Most comparisons are single runs.** Per-task outcomes flip between configurations often enough that individual
  task differences are not reliable. Category- and suite-level trends are more trustworthy.
- **Small categories:** w2s has 5 tasks; the reverse comprehension split covers 8.
- **The first agentic suite is too easy** to rank configurations: T1 solves all 6.
- **Agentic sessions are not seed-reproducible:** Hermes sends no sampling parameters (server defaults; it requests
  `reasoning_effort: medium`).
- **The first three agentic runs did not save the model's reasoning text.** Everything from the reruns on records the
  exact request and response of every model call, including reasoning and compaction events.
- **A grading bug in `redec` was found and fixed:** a text heuristic had zeroed a correct T1 solution. The
  corrected score is used above.

## 6. In progress / queued

- **Reruns (done, see 3.6):** T2 and T1, 3 runs each of `rebin` and `redec`. They measure median vs worst-case time, strategy choice
  (reading the disassembly vs black-box probing) and recovery.
- **Combined benchmark, 19-task subset** (the hard tasks plus the ones where configurations disagreed), one run
  each. The component configurations isolate which part of the adapter causes the strategy weakness:
  - T1
  - T2
  - pass blends with 50% / 25% / 15% of the first pass (LoopCD −0.5 / −0.25 / −0.15)
  - **coda LoRA off**
  - **cross-pass mixer at half strength**
  - LoopCD +0.05

## 7. Directions under consideration

- **Fix the weakness in the architecture rather than routing around it.** Identify the responsible component (blend,
  coda LoRA, mixer), then retrain that component on agentic trajectories if needed. Compare that against a separate
  behavioral LoRA.
- **Repeat layers 40–43 after the loop.** This needs engine work; the existing repeat only works before the loop.
- **Stage-based routing as a fallback** (T1 for discovery and verification, T2 + LoopCD for implementation).
  - It's feasible on the same weights: the prelude's KV cache is shareable between modes.
  - The rest of the cache (about 60%) would need a re-prefill at each switch.
  - Per-request T needs engine work.
- **Training data is accumulating as a byproduct.** Every agentic session saves:
  - the exact model inputs and outputs
  - reasoning
  - tool timings
  - compaction events
  - ground-truth grading
  - final workspace
  - the server and adapter configuration

  The goal is preference pairs: efficient trajectories versus detours.
- **Later:** recover KV capacity toward 819k; profile the prefill overhead.
