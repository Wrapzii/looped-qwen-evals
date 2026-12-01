A program validates licence keys with this function:

```python
AL = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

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
    return v[9] == (v[0] ^ v[7])
```

Produce four distinct valid keys:
- `k1` must start with `LUMA-`
- `k2` must start with `BNCH-`
- `k3` must start with `ZZZZ-`
- `k4` must have `9999` as its middle group


When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"k1": "LUMA-....-....", "k2": "BNCH-....-....", "k3": "ZZZZ-....-....", "k4": "....-9999-...."}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.