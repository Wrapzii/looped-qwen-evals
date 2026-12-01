

Looking at this disassembly, I need to trace through the x86-64 instructions carefully.

**System V ABI mapping:** `%rdi` = x, `%rsi` = lo, `%rdx` = hi, return in `%rax`

**Step-by-step analysis:**

1. **Swap logic (lines 0–b):** If `lo > hi`, skip the swap block. After this, `rsi = max(lo,hi)`, `rdx = min(lo,hi)`.

2. **Clamp x into range (lines 18–22):**
   - `cmovg %rdi,%rsi`: if `x > max(lo,hi)`, then `rsi = x`
   - `cmovle %rsi,%rdx`: if `x <= min(lo,hi)`, then `rdx = rsi`
   
   Result: `rdx = min(lo,hi)` unless `x < min(lo,hi)`, in which case `rdx = max(lo,hi)`.

3. **Hash computation (lines 26–31):**
   - `imul %rdx,%rax`: 64-bit multiply of the golden-ratio constant by `rdx` (low 64 bits)
   - `shr $0x3a,%rax`: logical right-shift by 58 (keeps top 6 bits)
   - `sub %rdx,%rax`: subtract `rdx`
   - (`and $0x7,%edx` is a dead store — `edx` is never read again)

**Python equivalent:**

```python
def cl(x: int, lo: int, hi: int) -> int:
    a = min(lo, hi)
    b = max(lo, hi)

    if x < a:
        rdx = b
    elif x <= b:
        rdx = a
    else:
        rdx = a

    CONST = 0x9e3779b97f4a7c15
    rdx_u = rdx & 0xFFFFFFFFFFFFFFFF
    product = (CONST * rdx_u) & 0xFFFFFFFFFFFFFFFF
    shifted = product >> 58
    result = (shifted - rdx_u) & 0xFFFFFFFFFFFFFFFF
    if result >= 0x8000000000000000:
        result -= 0x10000000000000000
    return result
```

**Manual trace for the two queries:**

- `cl(123456789, -1000, 1000)`: a=−1000, b=1000, x=123456789 > b → rdx=−1000. Product top-6-bits = 50. 50 − (2⁶⁴−1000) mod 2⁶⁴ = **1050**.

- `cl(-42, 99, -99)`: a=−99, b=99, x=−42 is in [a,b] → rdx=−99. Product top-6-bits = 63. 63 − (2⁶⁴−99) mod 2⁶⁴ = **162**.

```json
{"q1": 1050, "q2": 162}
```