

The constraints reduce to:

- `d0 ^ 0xCD` multiplied by `0x07` must equal `0xF3` → `d0 = 0x78` (`x`)
- For each next byte: `(d[i] + d[i-1]) & 0xFF ^ constant == target`

Solving sequentially gives:

```text
x 0 r _ v m !
```

```json
{"input": "x0r_vm!"}
```