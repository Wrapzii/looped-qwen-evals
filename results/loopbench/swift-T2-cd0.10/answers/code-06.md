

```python
"""Array utilities (reference implementations)."""

__all__ = ["count_pairs_within", "longest_unique_window", "top_k_frequent", "max_sum_subarray_len_k"]

import bisect


def count_pairs_within(nums, k):
    """Number of index pairs i < j with |nums[i] - nums[j]| <= k."""
    n = len(nums)
    if n < 2:
        return 0
    s = sorted(nums)
    total = 0
    for x in s:
        lo = bisect.bisect_left(s, x - k)
        hi = bisect.bisect_right(s, x + k)
        total += (hi - lo) - 1
    return total // 2


def longest_unique_window(seq):
    """(start, length) of the longest contiguous run with no repeated element; earliest start wins ties."""
    n = len(seq)
    if n == 0:
        return (0, 0)
    best_start = 0
    best_len = 0
    seen = {}
    left = 0
    for right in range(n):
        x = seq[right]
        if x in seen and seen[x] >= left:
            left = seen[x] + 1
        seen[x] = right
        curr_len = right - left + 1
        if curr_len > best_len:
            best_len = curr_len
            best_start = left
    return (best_start, best_len)


def top_k_frequent(items, k):
    """The k most frequent items, most frequent first; ties broken by first occurrence in `items`."""
    if not items:
        return []
    counts = {}
    first_idx = {}
    for i, x in enumerate(items):
        if x not in counts:
            counts[x] = 0
            first_idx[x] = i
        counts[x] += 1
    sorted_items = sorted(counts.keys(), key=lambda x: (-counts[x], first_idx[x]))
    return sorted_items[:k]


def max_sum_subarray_len_k(nums, k):
    """Maximum sum of a contiguous slice of length exactly k (None if k > len(nums) or k <= 0)."""
    n = len(nums)
    if k <= 0 or k > n:
        return None
    curr_sum = sum(nums[:k])
    max_sum = curr_sum
    for i in range(1, n - k + 1):
        curr_sum += nums[i + k - 1] - nums[i - 1]
        if curr_sum > max_sum:
            max_sum = curr_sum
    return max_sum
```