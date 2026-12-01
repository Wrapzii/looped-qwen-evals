`h` below is a bijection on 16-bit integers.

```python
def h(x: int) -> int:
    """x is a 16-bit unsigned integer (0..65535)"""
    x ^= x >> 7
    x = (x * 0x2F5) & 0xFFFF
    x ^= (x << 3) & 0xFFFF
    x = (x + 0x9E37) & 0xFFFF
    return x
```

1. Write `def inv(y: int) -> int` that returns the unique x with `h(x) == y`, in O(1)-ish time (no brute force over all 65536 values; it will be tested on hidden inputs). Put it in a ```python block.
2. Give x for y = 0x0000, 0x1234 and 0xBEEF (as decimal integers).

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"x_0000": <int>, "x_1234": <int>, "x_beef": <int>}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.