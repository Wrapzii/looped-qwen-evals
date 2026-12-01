The following Python function guards a tool. Recover the exact password string it accepts.

```python
import functools as _f
O=lambda s:[ord(c) for c in s]
K=bytes.fromhex('5a13772e')
_z=lambda q:[q[i^1] if (i^1)<len(q) else q[i] for i in range(len(q))]
def check(p):
    a=O(p)
    if len(a)-0xb: return 0
    b=[((x^K[i&3])+i*7)%256 for i,x in enumerate(a)]
    b=b[5:]+b[:5]
    return _f.reduce(lambda u,v:u and v,[x==y for x,y in zip(_z(b),[82, 132, 166, 116, 138, 168, 41, 55, 113, 19, 134])],1)
```

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"password": "<the password>"}
```
