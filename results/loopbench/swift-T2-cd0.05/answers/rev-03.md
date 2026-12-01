

Looking at this problem, I need to reverse the encoder steps in order:

1. **Reverse ROT13** (ROT13 is its own inverse)
2. **Reverse the string**
3. **Base64 decode**
4. **XOR with the key**

## Plaintext 1: `enc(?, b'\x00') == '3xKLfIzp'`

| Step | Result |
|------|--------|
| ROT13 decode | `3kXYsVma` |
| Reverse | `amVsYXk3` |
| Base64 decode | `6A 65 6C 61 79 33` |
| XOR with `00` | `6A 65 6C 61 79 33` |

**Plaintext: `jelay3`**

## Plaintext 2: `enc(?, b'\x01\x02') == 'mLQY212Lw1zL'`

| Step | Result |
|------|--------|
| ROT13 decode | `zYDL212Yj1mY` |
| Reverse | `Ym1jY212LDYZ` |
| Base64 decode | `62 6D 63 63 6D 76 2C 36 19` |
| XOR with `01 02` (cycling) | `63 6F 62 61 6C 74 2D 34 18` |

**Plaintext: `cobalt-4\x18`**

## Plaintext 3: `enc(?, b'\x05') == '==NLkEzLd0Jp3c2n'`

| Step | Result |
|------|--------|
| ROT13 decode | `==AYxRmYq0Wa3p2a` |
| Reverse | `a2p3aW0qYmRxYA==` |
| Base64 decode | `6B 69 77 69 6D 2A 62 64 71 60` |
| XOR with `05` | `6E 6C 72 6C 68 2F 67 61 74 65` |

**Plaintext: `nrlh/gate`**

```json
{"p1": "jelay3", "p2": "cobalt-4\u0018", "p3": "nrlh/gate"}
```