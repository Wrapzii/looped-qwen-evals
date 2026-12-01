<think>Working... {"decoy": 1}</think>
Here is the file:

```python
"""Array utilities (fast)."""
import bisect
from collections import Counter

__all__ = ["count_pairs_within", "longest_unique_window", "top_k_frequent", "max_sum_subarray_len_k"]


def count_pairs_within(nums, k):
    if k < 0:
        return 0
    a = sorted(nums)
    c = 0
    lo = 0
    for j, x in enumerate(a):
        while x - a[lo] > k:
            lo += 1
        c += j - lo
    return c


def longest_unique_window(seq):
    last = {}
    best = (0, 0)
    start = 0
    for j, x in enumerate(seq):
        p = last.get(x)
        if p is not None and p >= start:
            start = p + 1
        last[x] = j
        if j - start + 1 > best[1]:
            best = (start, j - start + 1)
    return best


def top_k_frequent(items, k):
    cnt = Counter(items)
    first = {}
    for i, x in enumerate(items):
        if x not in first:
            first[x] = i
    order = sorted(cnt, key=lambda x: (-cnt[x], first[x]))
    return order[:k] if k > 0 else []


def max_sum_subarray_len_k(nums, k):
    if k <= 0 or k > len(nums):
        return None
    s = sum(nums[:k])
    best = s
    for i in range(k, len(nums)):
        s += nums[i] - nums[i - k]
        if s > best:
            best = s
    return best
```
