A crackme embeds this stack VM:

```python
def check(prog: bytes, data: bytes) -> bool:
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
    return len(data) == 7 and acc == 1
```

and calls `check(bytes.fromhex("200010cd3210073310f340200120003110543210fc402002200131103e32109c40200320023110d3321002402004200331104b32109e40200520043110f432101740200620053110263210a840ff"), user_input)`. Find the input (7 bytes, all printable ASCII) that makes it return True. Give it as a string.

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"input": "<7 characters>"}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.