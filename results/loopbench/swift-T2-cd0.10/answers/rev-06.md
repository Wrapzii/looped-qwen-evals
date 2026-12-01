

Looking at this assembly, I need to trace through each instruction carefully.

## Step-by-step Analysis

**Bit swap phase (adjacent bit swap):**
- `ecx = x`, `edi = x*2` (32-bit wrap)
- `ecx = (x >> 1) & 0x55555555` — odd bits of x moved to even positions
- `edi = (x*2) & 0xAAAAAAAA` — even bits of x moved to odd positions
- `ecx |= edi` → **swapped = swap_adjacent_bits(x)**

**Rotate:**
- `edi = rol(swapped, 7)`

**Popcount loop (only if swapped ≠ 0):**
- Classic "clear lowest set bit" loop counting set bits in the rotated value
- Since rotation and bit-swapping both preserve popcount: `ecx = popcount(x)²`
- If x = 0, ecx stays 0

**Final XOR:**
- `eax = rotated ^ (rotated >> 13) ^ popcount(x)²`

## Python Implementation

```python
def g(x: int) -> int:
    x = x & 0xFFFFFFFF

    # Swap adjacent bits
    swapped = ((x >> 1) & 0x55555555) | ((x * 2) & 0xAAAAAAAA)
    swapped &= 0xFFFFFFFF

    # Rotate left by 7
    rotated = ((swapped << 7) | (swapped >> 25)) & 0xFFFFFFFF

    # Popcount (same for swapped, rotated, and x)
    pc = bin(swapped).count('1')
    pc_sq = pc * pc

    # Final: rotated ^ (rotated >> 13) ^ pc^2
    result = (rotated ^ (rotated >> 13) ^ pc_sq) & 0xFFFFFFFF
    return result
```

## Manual Verification

**g(1):**
- swapped = 2, rotated = rol(2,7) = 256, pc = 1, pc² = 1
- 256 ^ (256>>13) ^ 1 = 256 ^ 0 ^ 1 = **257**

**g(240):**
- 240 = 0xF0 = `11110000` → swapping adjacent pairs (11→11, 00→00) → swapped = 240
- rotated = rol(240,7) = 30720 = 0x7800
- pc = 4, pc² = 16
- 30720 ^ (30720>>13) ^ 16 = 0x7800 ^ 0x0003 ^ 0x0010 = 0x7813 = **30739**

```json
{"q1": 257, "q2": 30739}
```