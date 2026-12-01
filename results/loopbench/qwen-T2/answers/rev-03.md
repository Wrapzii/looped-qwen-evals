

Looking at this problem, I need to reverse the encoder steps in reverse order:

1. **Reverse ROT13** (ROT13 is its own inverse)
2. **Reverse the string**
3. **Base64 decode**
4. **XOR with the key** to recover the original bytes

## Solving each ciphertext

### 1. `enc(?, b'\x00') == '3xKLfIzp'`

| Step | Result |
|---|---|
| ROT13 decode | `3kXYsVmc` |
| Reverse | `cmVsYXk3` |
| Base64 decode | `6A 65 6C 61 79 37` |
| XOR with `00` | `6A 65 6C 61 79 37` → **`jelay7`** |

### 2. `enc(?, b'\x01\x02') == 'mLQY212Lw1zL'`

| Step | Result |
|---|---|
| ROT13 decode | `zYDL212Yj1mY` |
| Reverse | `Ym1jY212LDYz` |
| Base64 decode | `62 6D 63 63 6B 76 2C 36 33` |
| XOR with `01 02 01 02 01 02 01 02 01` | `63 6F 62 61 6A 74 2D 34 32` → **`cobajt-42`** |

### 3. `enc(?, b'\x05') == '==NLkEzLd0Jp3c2n'`

| Step | Result |
|---|---|
| ROT13 decode | `==AYxRmYq0Wc3p2a` |
| Reverse | `a2p3cW0qYmRxYA==` |
| Base64 decode (10 bytes) | `6B 6A 77 69 6D 2A 62 64 71 0C` |
| XOR with `05` (repeated) | `6E 6F 72 6C 68 2F 67 61 74 09` → **`norlh/gat\t`** |

The trailing `0x09` is a literal tab character — it's part of the plaintext.

```json
{"p1": "jelay7", "p2": "cobajt-42", "p3": "norlh/gat\t"}
```