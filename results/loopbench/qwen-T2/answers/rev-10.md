

Looking at the disassembly, I can recover the struct layout by examining the offsets and instruction types:

| Function | Instruction | Deduction |
|----------|------------|-----------|
| `set_tag` | `mov %sil,(%rdi)` | `tag` at offset **0**, 1 byte (char) |
| `get_w` | `movsd 0x8(%rdi),%xmm0` | `w` at offset **8**, 8 bytes (double) |
| `bump` | `movswl 0x10(%rdi),%eax` / `add %eax,0x14(%rdi)` | `id` at offset **16**, 2 bytes (short); `count` at offset **20**, 4 bytes (int) |
| `set_name` | `add $0x18,%rdi` / `mov $0x5,%edx` | `name` at offset **24**, 5 bytes (char[5]) |
| `add_total` | `mov 0x20(%rdi),%rax` / `add %rsi,%rax` | `total` at offset **32**, 8 bytes (long) |
| `has_flag` | `movzbl 0x28(%rdi),%eax` | `flags` at offset **40**, 1 byte (unsigned char) |
| `w_at` | `lea (%rsi,%rsi,2),%rax` → `shl $4,%rax` → stride = 3×16 = **48** | `sizeof(struct rec)` = **48** |

The padding between fields (7 bytes after `tag`, 2 after `id`, 3 after `name`, 7 after `flags`) accounts for alignment requirements and brings the total to exactly 48 bytes, consistent with the stride computed in `w_at`.

```json
{"tag_off": 0, "tag_size": 1, "w_off": 8, "w_size": 8, "id_off": 16, "id_size": 2, "count_off": 20, "count_size": 4, "name_off": 24, "name_size": 5, "total_off": 32, "total_size": 8, "flags_off": 40, "flags_size": 1, "sizeof": 48}
```