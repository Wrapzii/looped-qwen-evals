A config obfuscator uses this encoder:

```python
import base64, codecs
def enc(s: str, key: bytes) -> str:
    b = s.encode()
    b = bytes(x ^ key[i % len(key)] for i, x in enumerate(b))
    b = base64.b64encode(b)[::-1]
    return codecs.encode(b.decode(), "rot13")
```

Recover the three plaintexts:

1. `enc(?, b'\x00') == '3xKLfIzp'`
2. `enc(?, b'\x01\x02') == 'mLQY212Lw1zL'`
3. `enc(?, b'\x05') == '==NLkEzLd0Jp3c2n'`

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"p1": "<plaintext 1>", "p2": "<plaintext 2>", "p3": "<plaintext 3>"}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.