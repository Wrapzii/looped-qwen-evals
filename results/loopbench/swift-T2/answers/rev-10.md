

Looking at the disassembly, I can extract each field's offset and size:

- **`set_tag`**: `mov %sil, (%rdi)` → `tag` at offset **0**, size **1** (char)
- **`get_w`**: `movsd 0x8(%rdi), %xmm0` → `w` at offset **8**, size **8** (double)
- **`bump`**: `movswl 0x10(%rdi), %eax` / `add %eax, 0x14(%rdi)` → `id` at offset **16**, size **2** (short); `count` at offset **20**, size **2** (short)
- **`set_name`**: `add $0x18, %rdi` / `mov $0x5, %edx` → `name` at offset **24**, size **5** (char[5])
- **`add_total`**: `mov 0x20(%rdi), %rax` → `total` at offset **32**, size **8** (long long)
- **`has_flag`**: `movzbl 0x28(%rdi), %eax` → `flags` at offset **40**, size **1** (unsigned char)
- **`w_at`**: index stride = `rsi*3*16` = **48** → confirms `sizeof(struct rec) = 48`

The layout (with implicit padding):

| Offset | Field | Size | Notes |
|--------|-------|------|-------|
| 0 | tag | 1 | char |
| 1–7 | *(pad)* | 7 | align `w` to 8 |
| 8 | w | 8 | double |
| 16 | id | 2 | short |
| 20 | count | 2 | short |
| 24 | name | 5 | char[5] |
| 29–31 | *(pad)* | 3 | align `total` to 8 |
| 32 | total | 8 | long long |
| 40 | flags | 1 | unsigned char |
| 41–47 | *(pad)* | 7 | align struct to 8 |

```json
{"tag_off": 0, "tag_size": 1, "w_off": 8, "w_size": 8, "id_off": 16, "id_size": 2, "count_off": 20, "count_size": 2, "name_off": 24, "name_size": 5, "total_off": 32, "total_size": 8, "flags_off": 40, "flags_size": 1, "sizeof": 48}
```