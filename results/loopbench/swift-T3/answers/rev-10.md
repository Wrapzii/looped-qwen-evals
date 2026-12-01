

Looking at the disassembly, I can extract each field's offset and size:

| Field | Evidence | Offset | Size |
|-------|----------|--------|------|
| `tag` | `mov %sil,(%rdi)` – 1-byte store at 0 | 0 | 1 |
| `w` | `movsd 0x8(%rdi),%xmm0` – 8-byte load at 8 | 8 | 8 |
| `id` | `movswl 0x10(%rdi),%eax` – 2-byte load at 16 | 16 | 2 |
| `count` | `add %eax,0x14(%rdi)` – 2-byte add at 20 | 20 | 2 |
| `name` | `add $0x18,%rdi` + `mov $0x5,%edx` (strncpy limit) | 24 | 5 |
| `total` | `mov 0x20(%rdi),%rax` – 8-byte load/store at 32 | 32 | 8 |
| `flags` | `movzbl 0x28(%rdi),%eax` – 1-byte load at 40 | 40 | 1 |

**sizeof(struct rec):** In `w_at`, the index is computed as `rsi*3` then shifted left 4 → stride = 48 bytes per element. This confirms `sizeof(struct rec) = 48` (the trailing 7 bytes after `flags` are padding to satisfy the 8-byte alignment required by the `double` and `long long` members).

```json
{"tag_off": 0, "tag_size": 1, "w_off": 8, "w_size": 8, "id_off": 16, "id_size": 2, "count_off": 20, "count_size": 2, "name_off": 24, "name_size": 5, "total_off": 32, "total_size": 8, "flags_off": 40, "flags_size": 1, "sizeof": 48}
```