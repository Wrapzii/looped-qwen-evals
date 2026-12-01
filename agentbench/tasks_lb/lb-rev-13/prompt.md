Here is a tiny bytecode VM:

```python
def run(code, inp):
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
    return out
```

What list does `run(code, inp)` return for

`code = bytes.fromhex("03030503012b0302010400030a0001070100080103020100010200090300050303060200020000")`

`inp = [16, 119, 3, 196, 94, 33, 153]`

Give the list of output values as decimal integers.

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"out": [<int>, ...]}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.