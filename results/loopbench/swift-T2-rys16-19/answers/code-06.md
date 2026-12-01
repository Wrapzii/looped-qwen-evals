

```python
"""Array utilities (optimized implementations)."""

__all__ = ["count_pairs_within", "longest_unique_window", "top_k_frequent", "max_sum_subarray_len_k"]

import bisect
from collections import Counter


def count_pairs_within(nums, k):
    """Number of index pairs i < j with |nums[i] - nums[j]| <= k."""
    sorted_nums = sorted(nums)
    n = len(sorted_nums)
    c = 0
    for i in range(n):
        pos = bisect.bisect_right(sorted_nums, sorted_nums[i] + k)
        c += pos - i - 1
    return c


def longest_unique_window(seq):
    """(start, length) of the longest contiguous run with no repeated element; earliest start wins ties."""
    n = len(seq)
    best = (0, 0)
    seen = set()
    left = 0
    for right in range(n):
        while seq[right] in seen:
            seen.remove(seq[left])
            left += 1
        seen.add(seq[right])
        length = right - left + 1
        if length > best[1]:
            best = (left, length)
    return best


def top_k_frequent(items, k):
    """The k most frequent items, most frequent first; ties broken by first occurrence in `items`."""
    counts = Counter(items)
    first_occ = {}
    for i, x in enumerate(items):
        if x not in first_occ:
            first_occ[x] = i
    sorted_items = sorted(counts.keys(), key=lambda x: (-counts[x], first_occ[x]))
    return sorted_items[:k]


def max_sum_subarray_len_k(nums, k):
    """Maximum sum of a contiguous slice of length exactly k (None if k > len(nums) or k <= 0)."""
    if k <= 0 or k > len(nums):
        return None
    n = len(nums)
    prefix = [0] * (n + 1)
    for i in range(n):
        prefix[i + 1] = prefix[i] + nums[i]
    max_sum = prefix[k]
    for i in range(1, n - k + 1):
        s = prefix[i + k] - prefix[i]
        if s > max_sum:
            max_sum = s
    return max_sum
```