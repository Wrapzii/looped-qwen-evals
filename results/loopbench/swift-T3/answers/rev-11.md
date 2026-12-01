

Looking at this assembly, I need to trace through the logic:

1. If `a` is negative, negate it (work with absolute value)
2. If `a` is zero, return 0
3. Loop: extract the last digit (`a % 10`), add it to an accumulator with **alternating signs** (+, -, +, -, ...), then divide `a` by 10
4. Loop continues while `a > 9` (i.e., while there are more digits)
5. If the original `a` was negative, negate the final result

This computes the **alternating sum of digits** (least significant digit gets +1, next gets -1, etc.), with the overall sign flipped if the input was negative.

```python
def ds(a: int) -> int:
    if a == 0:
        return 0
    neg = a < 0
    if neg:
        a = -a
    result = 0
    sign = 1
    while a > 0:
        result += (a % 10) * sign
        sign = -sign
        a = a // 10
    if neg:
        result = -result
    return result
```

**Computing the answers:**

- `ds(918273)`: digits LSB→MSB: 3, 7, 2, 8, 1, 9 → 3 − 7 + 2 − 8 + 1 − 9 = **−18**
- `ds(-4096)`: |a| = 4096, digits LSB→MSB: 6, 9, 0, 4 → 6 − 9 + 0 − 4 = −7, negated → **7**

```json
{"q1": -18, "q2": 7}
```