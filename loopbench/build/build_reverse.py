"""Build the light-reversing tasks (rev-01..rev-17). Needs gcc/objdump + python3.12."""
import base64, codecs, dis, io, json, random, re, subprocess, tempfile, textwrap
from pathlib import Path
from bcommon import write_task, json_footer

R = random.Random(1234)
M32 = 0xFFFFFFFF


def objdump(csrc, funcs, opt="-O2"):
    d = Path(tempfile.mkdtemp())
    (d / "f.c").write_text(csrc)
    subprocess.run(["gcc", opt, "-fno-asynchronous-unwind-tables", "-fcf-protection=none", "-fno-stack-protector",
                    "-c", str(d / "f.c"), "-o", str(d / "f.o")], check=True)
    out = subprocess.run(["objdump", "-d", "--no-show-raw-insn", str(d / "f.o")], capture_output=True, text=True, check=True).stdout
    body = out.split("Disassembly of section .text:")[1].strip("\n")
    return body


def run_c(csrc, main_body, opt="-O2"):
    d = Path(tempfile.mkdtemp())
    (d / "m.c").write_text("#include <stdio.h>\n#include <string.h>\n#include <stddef.h>\n" + csrc + "\nint main(void){\n" + main_body + "\nreturn 0;}\n")
    subprocess.run(["gcc", opt, str(d / "m.c"), "-o", str(d / "m")], check=True)
    return subprocess.run([str(d / "m")], capture_output=True, text=True, check=True).stdout.split()


def fence(lang, s):
    return f"```{lang}\n{s.rstrip()}\n```"


# ---------------------------------------------------------------- rev-01 obfuscated python
def rev01():
    pw = "m1rr0r_m4z3"
    K = bytes.fromhex("5a13772e")
    a = [ord(c) for c in pw]
    b = [((x ^ K[i & 3]) + i * 7) % 256 for i, x in enumerate(a)]
    b = b[5:] + b[:5]
    b = [b[i ^ 1] if (i ^ 1) < len(b) else b[i] for i in range(len(b))]
    src = f'''import functools as _f
O=lambda s:[ord(c) for c in s]
K=bytes.fromhex('5a13772e')
_z=lambda q:[q[i^1] if (i^1)<len(q) else q[i] for i in range(len(q))]
def check(p):
    a=O(p)
    if len(a)-0xb: return 0
    b=[((x^K[i&3])+i*7)%256 for i,x in enumerate(a)]
    b=b[5:]+b[:5]
    return _f.reduce(lambda u,v:u and v,[x==y for x,y in zip(_z(b),{b!r})],1)
'''
    # sanity: the check accepts pw
    ns = {}
    exec(src, ns)
    assert ns["check"](pw) and not ns["check"]("m1rr0r_m4z4")
    prompt = ("The following Python function guards a tool. Recover the exact password string it accepts.\n\n"
              + fence("python", src) + json_footer('{"password": "<the password>"}'))
    spec = {"type": "json", "parts": [{"key": "password", "expected": pw, "how": "chars"}]}
    write_task("rev-01", "reverse", "obfuscated python password check", prompt, spec,
               f'```json\n{{"password": "{pw}"}}\n```', difficulty="medium")


# ---------------------------------------------------------------- rev-02 JS xor chain
def rev02():
    pw = "qu1ck_F0x!"
    a = [ord(c) for c in pw]
    X = [a[i] ^ a[i + 1] for i in range(9)]
    S = a[0] + a[9]
    m5 = a[5] % 5
    m2 = a[2] % 9
    sols = []
    for c0 in range(32, 127):
        v = [c0]
        for x in X:
            v.append(v[-1] ^ x)
        if all(32 <= t < 127 for t in v) and v[0] + v[9] == S and v[5] % 5 == m5 and v[2] % 9 == m2:
            sols.append("".join(map(chr, v)))
    assert sols == [pw], sols
    js = f'''function v(k) {{
  if (typeof k !== "string" || k.length !== 10) return false;
  const a = Array.from(k, c => c.charCodeAt(0));
  if (a.some(c => c < 32 || c > 126)) return false;
  const X = [{", ".join(hex(x) for x in X)}];
  for (let i = 0; i < 9; i++) if ((a[i] ^ a[i + 1]) !== X[i]) return false;
  if (a[0] + a[9] !== {S}) return false;
  if (a[5] % 5 !== {m5}) return false;
  return a[2] % 9 === {m2};
}}'''
    prompt = ("This JavaScript function validates a 10-character licence string. Find the (unique) string for which "
              "`v(k)` returns true.\n\n" + fence("javascript", js) + json_footer('{"key": "<the 10-character string>"}'))
    spec = {"type": "json", "parts": [{"key": "key", "expected": pw, "how": "chars"}]}
    write_task("rev-02", "reverse", "JS xor-chain licence check", prompt, spec, f'```json\n{{"key": "{pw}"}}\n```',
               difficulty="medium")


# ---------------------------------------------------------------- rev-03 multi-step decode
def rev03():
    def enc(s, key):
        b = s.encode()
        b = bytes(x ^ key[i % len(key)] for i, x in enumerate(b))
        b = base64.b64encode(b)[::-1]
        return codecs.encode(b.decode(), "rot13")
    items = [("relay7", b"\x00"), ("cobalt-42", b"\x01\x02"), ("north/gate", b"\x05")]
    cts = [(enc(p, k), k) for p, k in items]
    src = '''import base64, codecs
def enc(s: str, key: bytes) -> str:
    b = s.encode()
    b = bytes(x ^ key[i % len(key)] for i, x in enumerate(b))
    b = base64.b64encode(b)[::-1]
    return codecs.encode(b.decode(), "rot13")'''
    lines = "\n".join(f"{i + 1}. `enc(?, {k!r}) == {c!r}`" for i, (c, k) in enumerate(cts))
    prompt = ("A config obfuscator uses this encoder:\n\n" + fence("python", src) +
              "\n\nRecover the three plaintexts:\n\n" + lines +
              json_footer('{"p1": "<plaintext 1>", "p2": "<plaintext 2>", "p3": "<plaintext 3>"}'))
    spec = {"type": "json", "parts": [{"key": f"p{i + 1}", "expected": p, "how": "chars"} for i, (p, _) in enumerate(items)]}
    ref = "```json\n" + json.dumps({f"p{i + 1}": p for i, (p, _) in enumerate(items)}) + "\n```"
    write_task("rev-03", "reverse", "decode rot13/reverse/base64/xor pipeline", prompt, spec, ref, difficulty="hard")


# ---------------------------------------------------------------- rev-04 invert 16-bit hash
def h16(x):
    x ^= x >> 7
    x = (x * 0x2F5) & 0xFFFF
    x ^= (x << 3) & 0xFFFF
    x = (x + 0x9E37) & 0xFFFF
    return x


def rev04():
    table = {}
    for x in range(65536):
        table[h16(x)] = x
    assert len(table) == 65536
    asks = [0x0000, 0x1234, 0xBEEF]
    src = '''def h(x: int) -> int:
    """x is a 16-bit unsigned integer (0..65535)"""
    x ^= x >> 7
    x = (x * 0x2F5) & 0xFFFF
    x ^= (x << 3) & 0xFFFF
    x = (x + 0x9E37) & 0xFFFF
    return x'''
    hidden = [R.randrange(65536) for _ in range(40)]
    prompt = ("`h` below is a bijection on 16-bit integers.\n\n" + fence("python", src) +
              "\n\n1. Write `def inv(y: int) -> int` that returns the unique x with `h(x) == y`, in O(1)-ish time "
              "(no brute force over all 65536 values; it will be tested on hidden inputs). Put it in a ```python block.\n"
              "2. Give x for y = 0x0000, 0x1234 and 0xBEEF (as decimal integers)."
              + json_footer('{"x_0000": <int>, "x_1234": <int>, "x_beef": <int>}'))
    spec = {"type": "func", "func": "inv", "cases": [[y] for y in hidden], "expected": [table[y] for y in hidden],
            "weight": 0.6,
            "parts": [{"key": "x_0000", "expected": table[0], "how": "int"},
                      {"key": "x_1234", "expected": table[0x1234], "how": "int"},
                      {"key": "x_beef", "expected": table[0xBEEF], "how": "int"}]}
    inv_mul = pow(0x2F5, -1, 65536)
    ref = f'''```python
def inv(y):
    x = (y - 0x9E37) & 0xFFFF
    # undo x ^= x<<3 (repeat)
    r = x
    for _ in range(6):
        r = x ^ ((r << 3) & 0xFFFF)
    x = (r * {inv_mul}) & 0xFFFF
    r = x
    for _ in range(3):
        r = x ^ (r >> 7)
    return r
```
```json
{json.dumps({"x_0000": table[0], "x_1234": table[0x1234], "x_beef": table[0xBEEF]})}
```'''
    write_task("rev-04", "reverse", "invert a 16-bit xorshift-multiply hash", prompt, spec, ref, difficulty="hard")


# ---------------------------------------------------------------- asm -> python tasks
ASM_INTRO = ("Below is the x86-64 disassembly (GCC, System V ABI, AT&T syntax) of a small C function compiled with {opt}. "
             "The C source is not available.\n\n")


def asm_func_task(tid, title, csrc, fname, sig_c, py_sig, ret_note, cases_c, cases_py, asks, opt="-O2",
                  argconv=None, ref_py=None, difficulty="medium", extra=""):
    asm = objdump(csrc, [fname], opt)
    # expected values from the real compiled code
    calls = "\n".join(f'printf("%lld\\n", (long long)({fname}({c})));' for c in cases_c)
    vals = [int(v) for v in run_c(csrc, calls, opt)]
    n_hidden = len(cases_c) - len(asks)
    hidden_vals, ask_vals = vals[:n_hidden], vals[n_hidden:]
    ask_lines = "\n".join(f"   - `{fname}({a})`" for a in asks)
    keys = ", ".join(f'"q{i + 1}": <int>' for i in range(len(asks)))
    prompt = (ASM_INTRO.format(opt=opt) + f"C signature: `{sig_c}`\n\n" + fence("asm", asm) + "\n\n" + extra +
              f"1. Write an equivalent Python function `{py_sig}` in a ```python block. {ret_note} "
              "It will be run on hidden inputs and must match the compiled code exactly.\n"
              f"2. What does the C function return for:\n{ask_lines}\n" + json_footer("{" + keys + "}"))
    spec = {"type": "func", "func": fname, "cases": cases_py[:n_hidden], "expected": hidden_vals, "weight": 0.7,
            "argconv": argconv,
            "parts": [{"key": f"q{i + 1}", "expected": v, "how": "int"} for i, v in enumerate(ask_vals)]}
    ref = (fence("python", ref_py) + "\n" + fence("json", json.dumps({f"q{i + 1}": v for i, v in enumerate(ask_vals)})))
    # sanity-check ref_py on host (our own code)
    ns = {}
    exec(ref_py, ns)
    for a, e in zip(cases_py, vals):
        a2 = [x.encode("latin1") if (argconv == "bytes" and isinstance(x, str)) else x for x in a]
        got = ns[fname](*a2)
        assert got == e, (tid, a, got, e)
    write_task(tid, "reverse", title, prompt, spec, ref, difficulty=difficulty)


def rev05():
    c = r'''unsigned f(unsigned x){ unsigned s=0; for(int i=0;i<40 && x>1;i++){ if(x%3==0) x/=3; else if(x&1) x=x*5+1; else x>>=1; s+= x ^ i;} return s;}'''
    ins = [0, 1, 2, 3, 9, 10, 4294967295, 2147483647] + [R.randrange(2**32) for _ in range(22)]
    asks = [7, 100]
    ref = '''def f(x):
    s = 0
    i = 0
    while i < 40 and x > 1:
        if x % 3 == 0: x //= 3
        elif x & 1: x = (x * 5 + 1) & 0xFFFFFFFF
        else: x >>= 1
        s = (s + (x ^ i)) & 0xFFFFFFFF
        i += 1
    return s'''
    asm_func_task("rev-05", "asm: loop with magic-number division", c, "f", "unsigned f(unsigned x)", "f(x: int) -> int",
                  "Return the value as an unsigned 32-bit integer (0..2**32-1).",
                  [f"{v}u" for v in ins + asks], [[v] for v in ins + asks], [str(a) for a in asks], ref_py=ref, difficulty="medium")


def rev06():
    c = r'''unsigned g(unsigned x){ x = ((x>>1)&0x55555555u)|((x&0x55555555u)<<1); x = (x<<7)|(x>>25); int c=0; unsigned y=x; while(y){y&=y-1;c++;} return x ^ (x>>13) ^ (unsigned)(c*c); }'''
    ins = [0, 1, 0x80000000, 0xFFFFFFFF, 0x12345678] + [R.randrange(2**32) for _ in range(25)]
    asks = [1, 0xF0]
    ref = '''def g(x):
    M = 0xFFFFFFFF
    x = ((x >> 1) & 0x55555555) | ((x & 0x55555555) << 1)
    x &= M
    x = ((x << 7) | (x >> 25)) & M
    c = bin(x).count("1")
    return (x ^ (x >> 13) ^ (c * c)) & M'''
    asm_func_task("rev-06", "asm: bit swaps, rotate, popcount", c, "g", "unsigned g(unsigned x)", "g(x: int) -> int",
                  "Return the value as an unsigned 32-bit integer.",
                  [f"{v}u" for v in ins + asks], [[v] for v in ins + asks], [str(a) for a in asks], ref_py=ref, difficulty="medium")


def rev07():
    c = r'''long h(const int *a, int n){ long best=0, cur=0; for(int i=0;i<n;i++){ int v = (i%3==2) ? -a[i] : a[i]; cur += v; if (cur < 0) cur = 0; if (cur > best) best = cur; } return best; }'''
    arrs = []
    for _ in range(24):
        n = R.randrange(0, 12)
        arrs.append([R.randrange(-50, 51) for _ in range(n)])
    asks = [[5, -2, 3, 4, -10, 8, 1], [-1, -2, -3, 7, 7, 7]]
    allarr = arrs + asks
    cases_c = []
    for a in allarr:
        lit = "(int[]){" + ",".join(map(str, a or [0])) + "}"
        cases_c.append(f"{lit}, {len(a)}")
    ref = '''def h(a):
    best = cur = 0
    for i, x in enumerate(a):
        v = -x if i % 3 == 2 else x
        cur += v
        if cur < 0: cur = 0
        if cur > best: best = cur
    return best'''
    asm_func_task("rev-07", "asm: array scan", c, "h", "long h(const int *a, int n)", "h(a: list[int]) -> int",
                  "The Python version takes the array as a list (n == len(a)); values are small so no overflow occurs.",
                  cases_c, [[a] for a in allarr], [f"{{{','.join(map(str, a))}}}, {len(a)}" for a in asks], ref_py=ref,
                  difficulty="easy")


def rev08():
    c = r'''unsigned hs(const char *s){ unsigned h=2166136261u; for(;*s;s++){ h ^= (unsigned char)*s; h *= 16777619u; h = (h<<5)|(h>>27);} return h ^ (h>>16);}'''
    words = ["", "a", "loop", "hermes", "Hello, World!", "\x7f\x80\xff"] + ["".join(chr(R.randrange(32, 127)) for _ in range(R.randrange(1, 15))) for _ in range(20)]
    asks = ["ab", "xyz"]
    allw = words + asks

    def clit(s):
        return '"' + "".join(f"\\x{ord(ch):02x}" for ch in s) + '"'
    ref = '''def hs(s):
    h = 2166136261
    for b in s:
        h ^= b
        h = (h * 16777619) & 0xFFFFFFFF
        h = ((h << 5) | (h >> 27)) & 0xFFFFFFFF
    return h ^ (h >> 16)'''
    asm_func_task("rev-08", "asm: string hash", c, "hs", "unsigned hs(const char *s)", "hs(s: bytes) -> int",
                  "The Python version takes the NUL-free byte string as `bytes`; return an unsigned 32-bit int.",
                  [clit(w) for w in allw], [[w] for w in allw], [f'"{a}"' for a in asks], argconv="bytes", ref_py=ref,
                  difficulty="medium")


def rev11():
    c = r'''int ds(int a){ unsigned u = a < 0 ? -(unsigned)a : (unsigned)a; int s = 0, k = 1; while(u){ s += (int)(u % 10) * k; k = -k; u /= 10;} return a < 0 ? -s : s; }'''
    ins = [0, 5, -5, 10, -10, 2147483647, -2147483647 - 1, 9090, -1234567] + [R.randrange(-2**31, 2**31) for _ in range(21)]
    asks = [918273, -4096]
    ref = '''def ds(a):
    u = (-a) & 0xFFFFFFFF if a < 0 else a
    s, k = 0, 1
    while u:
        s += (u % 10) * k
        k = -k
        u //= 10
    return -s if a < 0 else s'''
    asm_func_task("rev-11", "asm: digit loop with reciprocal multiply", c, "ds", "int ds(int a)", "ds(a: int) -> int",
                  "Return a signed int (results always fit).",
                  [str(v) if v != -2**31 else "(-2147483647-1)" for v in ins + asks], [[v] for v in ins + asks],
                  [str(a) for a in asks], ref_py=ref, difficulty="medium")


def rev12():
    c = r'''long long cl(long long x, long long lo, long long hi){ if (lo > hi) { long long t=lo; lo=hi; hi=t;} x = x < lo ? lo : (x > hi ? hi : x); return (long long)(((unsigned long long)x * 0x9E3779B97F4A7C15ULL) >> 58) - (x & 7); }'''
    cases = [(5, 0, 10), (-5, 0, 10), (50, 10, 0), (7, 7, 7), (1 << 40, -3, 1 << 41)] + \
        [(R.randrange(-10**6, 10**6), R.randrange(-10**6, 10**6), R.randrange(-10**6, 10**6)) for _ in range(25)]
    asks = [(123456789, -1000, 1000), (-42, 99, -99)]
    allc = cases + asks
    ref = '''def cl(x, lo, hi):
    if lo > hi: lo, hi = hi, lo
    x = lo if x < lo else (hi if x > hi else x)
    M = 0xFFFFFFFFFFFFFFFF
    return ((((x & M) * 0x9E3779B97F4A7C15) & M) >> 58) - (x & 7)'''
    asm_func_task("rev-12", "asm: clamp + 64-bit multiplicative hash", c, "cl",
                  "long long cl(long long x, long long lo, long long hi)", "cl(x: int, lo: int, hi: int) -> int",
                  "Return a signed 64-bit value as a Python int.",
                  [f"{a}LL, {b}LL, {d}LL" for a, b, d in allc], [list(t) for t in allc],
                  [f"{a}, {b}, {d}" for a, b, d in asks], ref_py=ref, difficulty="medium")


# ---------------------------------------------------------------- rev-09 off-by-one from disassembly
def rev09():
    c = r'''int parse_kv(const char *in, char *key, int keycap) {
  int i = 0;
  while (in[i] && in[i] != '=') {
     if (i > keycap) return -1;
     key[i] = in[i]; i++;
  }
  key[i] = 0;
  if (in[i] != '=') return -2;
  return i + 1;
}'''
    asm = objdump(c, ["parse_kv"])
    addrs = []
    for ln in asm.splitlines():
        m = re.match(r"\s*([0-9a-f]+):\s+(\S+)\s+(.*)", ln)
        if m and m.group(2) == "cmp" and "%ecx,%edx" in m.group(3):
            a = int(m.group(1), 16)
            addrs = [a]
            # the conditional jump right after it
    lines = [l for l in asm.splitlines() if re.match(r"\s*[0-9a-f]+:", l)]
    for i, l in enumerate(lines):
        if int(l.split(":")[0], 16) == addrs[0]:
            addrs.append(int(lines[i + 1].split(":")[0], 16))
    assert len(addrs) == 2, addrs
    prompt = (ASM_INTRO.format(opt="-O2") +
              "C signature: `int parse_kv(const char *in, char *key, int keycap)`\n\n"
              "Documented contract: copy the key part of `in` (everything before the first '=') into the buffer `key`, "
              "whose size is `keycap` bytes, and NUL-terminate it. Return the index just past the '=' on success, "
              "-1 if the key does not fit in the buffer (including its NUL terminator), and -2 if there is no '='.\n\n"
              + fence("asm", asm) +
              "\n\nThe implementation has a memory-safety bug. Answer:\n"
              "1. `bug_addr`: the offset (hex, e.g. \"0x1f\") of the instruction that implements the faulty bound check "
              "(either the compare or its conditional jump is accepted).\n"
              "2. `max_key_len`: with keycap = 8, the length of the longest key (characters before '=') that the function "
              "accepts without returning -1.\n"
              "3. `bytes_written`: with keycap = 8 and that longest key, the total number of bytes written to `key` "
              "(including the NUL).\n"
              "4. `ret_abc`: the return value for in = \"abc=1\", keycap = 8.\n"
              "5. `ret_noeq`: the return value for in = \"abcdef\", keycap = 8.\n"
              "6. `ret_empty`: the return value for in = \"=x\", keycap = 0.\n"
              "7. `fix`: which corrected C check (placed where the original check is, before the copy) matches the "
              "contract: A) `if (i > keycap - 1) return -1;`  B) `if (i >= keycap - 1) return -1;`  "
              "C) `if (i >= keycap) return -1;`  D) `if (i + 1 > keycap + 1) return -1;`  (answer with the letter)\n"
              + json_footer('{"bug_addr": "0x..", "max_key_len": <int>, "bytes_written": <int>, "ret_abc": <int>, '
                            '"ret_noeq": <int>, "ret_empty": <int>, "fix": "<letter>"}'))
    # ret_empty: in="=x" -> loop not entered; key[0]=0 writes even with keycap 0 (also a bug) -> returns 1
    exp = {"bug_addr": [hex(a) for a in addrs], "max_key_len": 9, "bytes_written": 10, "ret_abc": 4, "ret_noeq": -2,
           "ret_empty": 1, "fix": "B"}
    spec = {"type": "json", "parts": [
        {"key": "bug_addr", "expected": addrs, "how": "hex"},
        {"key": "max_key_len", "expected": 9, "how": "int"},
        {"key": "bytes_written", "expected": 10, "how": "int"},
        {"key": "ret_abc", "expected": 4, "how": "int"},
        {"key": "ret_noeq", "expected": -2, "how": "int"},
        {"key": "ret_empty", "expected": 1, "how": "int"},
        {"key": "fix", "expected": "B", "how": "str"}]}
    ref_d = dict(exp)
    ref_d["bug_addr"] = hex(addrs[0])
    write_task("rev-09", "reverse", "off-by-one in key parser from disassembly", prompt, spec,
               fence("json", json.dumps(ref_d)), difficulty="medium")


# ---------------------------------------------------------------- rev-10 struct layout
def rev10():
    st = r'''struct rec { char tag; double w; short id; int count; char name[5]; long long total; unsigned char flags; };'''
    funcs = r'''
void set_tag(struct rec *r, char t){ r->tag = t; }
double get_w(const struct rec *r){ return r->w; }
void bump(struct rec *r){ r->count += r->id; }
long long add_total(struct rec *r, long long d){ r->total += d; return r->total; }
void set_name(struct rec *r, const char *s){ strncpy(r->name, s, sizeof r->name); }
int has_flag(const struct rec *r, int bit){ return (r->flags >> bit) & 1; }
double w_at(const struct rec *r, long i){ return r[i].w; }
'''
    csrc = "#include <string.h>\n" + st + funcs
    asm = objdump(csrc, [])
    names = ["tag", "w", "id", "count", "name", "total", "flags"]
    main = "\n".join(f'printf("%zu %zu\\n", offsetof(struct rec,{n}), sizeof(((struct rec*)0)->{n}));' for n in names)
    main += '\nprintf("%zu\\n", sizeof(struct rec));'
    vals = list(map(int, run_c(st, main)))
    exp = {}
    for i, n in enumerate(names):
        exp[f"{n}_off"] = vals[2 * i]
        exp[f"{n}_size"] = vals[2 * i + 1]
    exp["sizeof"] = vals[-1]
    prompt = (ASM_INTRO.format(opt="-O2").replace("a small C function", "several small C functions") +
              "They all operate on one `struct rec` whose definition is lost. The functions are:\n"
              "`set_tag` (stores a char field `tag`), `get_w` (returns double field `w`), `bump` (adds field `id` to field "
              "`count`), `add_total` (adds to field `total`, returns it), `set_name` (strncpy into the char-array field `name`, "
              "using sizeof of that array as the limit), `has_flag` (tests a bit of field `flags`), `w_at` (returns `r[i].w`).\n\n"
              + fence("asm", asm) +
              "\n\nRecover the layout: for each field give its byte offset and size in bytes (for `name`, the size of "
              "the whole array), and `sizeof(struct rec)`." +
              json_footer('{' + ", ".join(f'"{n}_off": <int>, "{n}_size": <int>' for n in names) + ', "sizeof": <int>}'))
    spec = {"type": "json", "parts": [{"key": k, "expected": v, "how": "int"} for k, v in exp.items()]}
    write_task("rev-10", "reverse", "recover struct layout from accessor asm", prompt, spec, fence("json", json.dumps(exp)),
               difficulty="medium")


# ---------------------------------------------------------------- rev-13 register VM trace
VM13 = '''def run(code, inp):
    r = [0] * 4
    pc, out, steps = 0, [], 0
    while pc + 2 < len(code) and steps < 10000:
        op, a, b = code[pc], code[pc + 1], code[pc + 2]
        pc += 3; steps += 1
        if   op == 0x3: r[a] = b
        elif op == 0x7: r[a] = (r[a] + r[b]) & 0xFF
        elif op == 0x1: r[a] = (r[a] * r[b]) & 0xFF
        elif op == 0xA: r[a] ^= r[b]
        elif op == 0x5:
            if r[a]: pc = b * 3
        elif op == 0x9: r[a] = (r[a] - 1) & 0xFF
        elif op == 0x2: out.append(r[a])
        elif op == 0x6: r[a], r[b] = r[b], r[a]
        elif op == 0x4: r[a] = inp[r[b] % len(inp)]
        elif op == 0x8: r[a] = ((r[a] >> b) | (r[a] << (8 - b))) & 0xFF
    return out'''


def rev13():
    # program: r3 = 5 (counter); loop: r0 = inp[r3]; r0 ^= r1; r1 = r1 + r0 ; rotr r1,3; out r1; r2=r2*r0; dec r3; jnz r3 loop; out r2
    prog = [
        0x3, 3, 5,     # 0: r3 = 5
        0x3, 1, 0x2B,  # 1: r1 = 0x2b
        0x3, 2, 1,     # 2: r2 = 1
        0x4, 0, 3,     # 3: r0 = inp[r3 % n]
        0xA, 0, 1,     # 4: r0 ^= r1
        0x7, 1, 0,     # 5: r1 += r0
        0x8, 1, 3,     # 6: r1 = rotr(r1, 3)
        0x2, 1, 0,     # 7: out r1
        0x1, 2, 0,     # 8: r2 *= r0
        0x9, 3, 0,     # 9: r3 -= 1
        0x5, 3, 3,     # 10: if r3: goto 3
        0x6, 2, 0,     # 11: swap r2, r0
        0x2, 0, 0,     # 12: out r0
    ]
    inp = [0x10, 0x77, 0x03, 0xC4, 0x5E, 0x21, 0x99]
    ns = {}
    exec(VM13, ns)
    out = ns["run"](prog, inp)
    hexprog = " ".join(f"{b:02x}" for b in prog)
    prompt = ("Here is a tiny bytecode VM:\n\n" + fence("python", VM13) +
              f"\n\nWhat list does `run(code, inp)` return for\n\n`code = bytes.fromhex(\"{hexprog.replace(' ', '')}\")`\n\n"
              f"`inp = {inp}`\n\nGive the list of output values as decimal integers."
              + json_footer('{"out": [<int>, ...]}'))
    spec = {"type": "json", "parts": [{"key": "out", "expected": out, "how": "intlist"}]}
    # partial credit per position: custom grader below
    write_task("rev-13", "reverse", "trace a register-VM program", prompt, spec, fence("json", json.dumps({"out": out})),
               grader_py=LIST_GRADER.format(key="out"), difficulty="medium")


LIST_GRADER = '''import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import lbcommon as C


def grade(content, tdir):
    spec = json.loads((Path(tdir) / "hidden" / "spec.json").read_text())
    exp = spec["parts"][0]["expected"]
    ans = C.extract_json(content) or {{}}
    got = ans.get("{key}")
    if not isinstance(got, list):
        return {{"score": 0.0, "subs": {{}}, "notes": "no list"}}
    subs = {{}}
    hit = 0
    for i, e in enumerate(exp):
        try:
            ok = i < len(got) and int(got[i]) == e
        except Exception:
            ok = False
        subs[f"pos{{i}}"] = float(ok)
        hit += ok
    score = hit / max(len(exp), len(got))
    return {{"score": score, "subs": subs, "notes": ""}}
'''


# ---------------------------------------------------------------- rev-14 stack-VM crackme
VM14 = '''def check(prog: bytes, data: bytes) -> bool:
    st, pc, acc = [], 0, 1
    while pc < len(prog):
        op = prog[pc]; pc += 1
        if op == 0x10:   st.append(prog[pc]); pc += 1           # PUSH imm8
        elif op == 0x20: st.append(data[prog[pc]]); pc += 1     # LOAD data[imm8]
        elif op == 0x31: b, a = st.pop(), st.pop(); st.append((a + b) & 0xFF)
        elif op == 0x32: b, a = st.pop(), st.pop(); st.append(a ^ b)
        elif op == 0x33: b, a = st.pop(), st.pop(); st.append((a * b) & 0xFF)
        elif op == 0x40: b, a = st.pop(), st.pop(); acc &= int(a == b)
        elif op == 0xFF: break
    return len(data) == 7 and acc == 1'''


def rev14():
    secret = b"x0r_vm!"
    R2 = random.Random(77)
    prog = []
    for i in range(7):
        k = R2.randrange(1, 255)
        mul = R2.choice([3, 5, 7, 9])
        if i == 0:
            t = ((secret[0] ^ k) * mul) & 0xFF
            prog += [0x20, 0, 0x10, k, 0x32, 0x10, mul, 0x33, 0x10, t, 0x40]
        else:
            t = ((secret[i] + secret[i - 1]) ^ k) & 0xFF
            prog += [0x20, i, 0x20, i - 1, 0x31, 0x10, k, 0x32, 0x10, t, 0x40]
    prog += [0xFF]
    ns = {}
    exec(VM14, ns)
    assert ns["check"](bytes(prog), secret)
    # uniqueness over printable ascii: first char determined by multiply (odd -> bijective)
    hexprog = bytes(prog).hex()
    prompt = ("A crackme embeds this stack VM:\n\n" + fence("python", VM14) +
              f"\n\nand calls `check(bytes.fromhex(\"{hexprog}\"), user_input)`. Find the input (7 bytes, all printable "
              "ASCII) that makes it return True. Give it as a string." + json_footer('{"input": "<7 characters>"}'))
    spec = {"type": "json", "parts": [{"key": "input", "expected": secret.decode(), "how": "chars"}]}
    write_task("rev-14", "reverse", "stack-VM crackme", prompt, spec, fence("json", json.dumps({"input": secret.decode()})),
               difficulty="hard")


# ---------------------------------------------------------------- rev-15 keygen
KEYVAL = '''AL = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

def valid(key: str) -> bool:
    parts = key.split("-")
    if len(parts) != 3 or any(len(p) != 4 for p in parts):
        return False
    try:
        v = [AL.index(c) for c in "".join(parts)]
    except ValueError:
        return False
    if sum(v[:4]) % 32 != v[11]:
        return False
    if (v[4] * v[5] + v[6]) % 32 != v[10]:
        return False
    x = 0
    for c in v[:8]:
        x = (x * 7 + c) % 31
    if x != v[8]:
        return False
    return v[9] == (v[0] ^ v[7])'''

KEYGEN_GRADER = '''import sys, json, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lib"))
import lbcommon as C

# the validator is OUR code; the model's keys are only passed to it as strings
''' + KEYVAL + '''

REQ = [("k1", lambda k: k.startswith("LUMA-")), ("k2", lambda k: k.startswith("BNCH-")),
       ("k3", lambda k: k.startswith("ZZZZ-")), ("k4", lambda k: k[5:9] == "9999")]


def grade(content, tdir):
    ans = C.extract_json(content) or {}
    subs, keys = {}, set()
    for name, req in REQ:
        k = ans.get(name)
        ok = isinstance(k, str) and len(k) == 14 and req(k) and valid(k) and k not in keys
        if ok:
            keys.add(k)
        subs[name] = float(ok)
    return {"score": sum(subs.values()) / len(REQ), "subs": subs, "notes": ""}
'''


def keygen(prefix=None, g2=None):
    AL = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    for _ in range(100000):
        v = [R.randrange(32) for _ in range(12)]
        if prefix:
            v[:4] = [AL.index(c) for c in prefix]
        if g2:
            v[4:8] = [AL.index(c) for c in g2]
        v[11] = sum(v[:4]) % 32
        v[10] = (v[4] * v[5] + v[6]) % 32
        x = 0
        for c in v[:8]:
            x = (x * 7 + c) % 31
        v[8] = x
        v[9] = v[0] ^ v[7]
        s = "".join(AL[i] for i in v)
        return s[:4] + "-" + s[4:8] + "-" + s[8:]


def rev15():
    prompt = ("A program validates licence keys with this function:\n\n" + fence("python", KEYVAL) +
              "\n\nProduce four distinct valid keys:\n- `k1` must start with `LUMA-`\n- `k2` must start with `BNCH-`\n"
              "- `k3` must start with `ZZZZ-`\n- `k4` must have `9999` as its middle group\n"
              + json_footer('{"k1": "LUMA-....-....", "k2": "BNCH-....-....", "k3": "ZZZZ-....-....", "k4": "....-9999-...."}'))
    keys = {"k1": keygen("LUMA"), "k2": keygen("BNCH"), "k3": keygen("ZZZZ"), "k4": keygen(None, "9999")}
    ns = {}
    exec(KEYVAL, ns)
    assert all(ns["valid"](k) for k in keys.values())
    write_task("rev-15", "reverse", "keygen for a licence validator", prompt, {"type": "custom"}, fence("json", json.dumps(keys)),
               grader_py=KEYGEN_GRADER, difficulty="medium")


# ---------------------------------------------------------------- rev-16 known-plaintext cipher
def rev16():
    key = [7, 19, 2]   # H T C

    def enc(p):
        c = "".join(chr((ord(ch) - 65 + key[i % 3]) % 26 + 65) for i, ch in enumerate(p))
        return "".join(c[i:i + 4][::-1] for i in range(0, len(c), 4))
    pairs = ["ATTACKATDAWN", "MEETMEBYTHEOAK", "SENDMOREFUELNOW"]
    target = "THEKEYISUNDERTHEMAT"
    lines = "\n".join(f"- `{p}` -> `{enc(p)}`" for p in pairs)
    prompt = ("An old field cipher works on uppercase A-Z only. You captured these plaintext/ciphertext pairs "
              "(each message encrypted independently with the same key):\n\n" + lines +
              f"\n\nWork out how the cipher works and decrypt `{enc(target)}`. Also give the key as the list of "
              "per-position letter shifts (0-25) that repeats." + json_footer('{"plaintext": "<A-Z string>", "shifts": [<int>, ...]}'))
    spec = {"type": "json", "parts": [{"key": "plaintext", "expected": target, "how": "chars", "weight": 3},
                                      {"key": "shifts", "expected": key, "how": "intlist", "weight": 1}]}
    write_task("rev-16", "reverse", "known-plaintext: shift cipher + block reversal", prompt, spec,
               fence("json", json.dumps({"plaintext": target, "shifts": key})), difficulty="medium")


# ---------------------------------------------------------------- rev-17 python bytecode
def rev17():
    src = '''def mystery(xs, k):
    seen = {}
    out = []
    for i, x in enumerate(xs):
        y = (x * k + i) % 17
        if y in seen and seen[y] < i - 1:
            out.append(y * (i - seen[y]))
        seen[y] = i
    return sum(out) - len(seen) if out else -len(xs)
'''
    ns = {}
    exec(src, ns)
    buf = io.StringIO()
    dis.dis(ns["mystery"], file=buf)
    listing = re.sub(r"^\s*\d+\s+", lambda m: m.group(0), buf.getvalue())
    cases = []
    for _ in range(30):
        n = R.randrange(0, 25)
        cases.append([[R.randrange(-20, 60) for _ in range(n)], R.randrange(-5, 9)])
    asks = [[[3, 20, 3, 37, 54, 3, 20], 1], [[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20], 4]]
    allc = cases + asks
    vals = [ns["mystery"](*c) for c in allc]
    prompt = ("This is `dis.dis()` output (CPython 3.12) of a function `mystery(xs, k)`; the source is lost.\n\n"
              + fence("text", listing) +
              "\n\n1. Reconstruct it as Python source `def mystery(xs, k)` in a ```python block (tested on hidden inputs).\n"
              f"2. What is `mystery({asks[0][0]}, {asks[0][1]})`?\n3. What is `mystery(list(range(1, 21)), 4)`?"
              + json_footer('{"q1": <int>, "q2": <int>}'))
    spec = {"type": "func", "func": "mystery", "cases": cases, "expected": vals[:len(cases)], "weight": 0.7,
            "parts": [{"key": "q1", "expected": vals[-2], "how": "int"}, {"key": "q2", "expected": vals[-1], "how": "int"}]}
    write_task("rev-17", "reverse", "reconstruct function from CPython bytecode", prompt, spec,
               fence("python", src) + "\n" + fence("json", json.dumps({"q1": vals[-2], "q2": vals[-1]})), difficulty="medium")


if __name__ == "__main__":
    for fn in [rev01, rev02, rev03, rev04, rev05, rev06, rev07, rev08, rev09, rev10, rev11, rev12, rev13, rev14, rev15,
               rev16, rev17]:
        fn()
