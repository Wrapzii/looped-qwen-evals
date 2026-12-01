

Looking at this assembly, I need to trace through the x86-64 instructions to understand the C function's logic.

**System V ABI mapping:** `%rdi` = x, `%rsi` = lo, `%rdx` = hi

**Step 1 – Normalize lo/hi (handle lo > hi):**
- If `lo > hi` (signed), skip the swap → `rsi = lo`, `rdx = hi`
- Otherwise swap → `rsi = hi`, `rdx = lo`

Result: `rsi = max(lo,hi)`, `rdx = min(lo,hi)`

**Step 2 – Clamp x into [min, max]: