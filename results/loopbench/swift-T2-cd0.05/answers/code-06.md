

```python
"""Array utilities (reference implementations)."""

__all__ = ["count_pairs_within", "longest_unique_window", "top_k_frequent", "max_sum_subarray_len_k"]


def count_pairs_within(nums, k):
    """Number of index pairs i < j with |nums[i] - nums[j]| <= k."""
    n = len(nums)
    if n < 2:
        return 0
    sorted_nums = sorted(nums)
    from bisect import bisect_left, bisect_right
    total = 0
    for x in sorted_nums:
        lo = bisect_left(sorted_nums, x - k)
        hi = bisect_right(sorted_nums, x + k)
        total += (hi - lo)
    return total // 2


def longest_unique_window(seq):
    """(start, length) of the longest contiguous run with no repeated element; earliest start wins ties."""
    if not seq:
        return (0, 0)
    start = 0
    best_start = 0
    best_len = 0
    last_seen = {}
    for i, x in enumerate(seq):
        if x in last_seen and last_seen[x] >= start:
            start = last_seen[x] + 1
        last_seen[x] = i
        curr_len = i - start + 1
        if curr_len > best_len:
            best_len = curr_len
            best_start = start
    return (best_start, best_len)


def top_k_frequent(items, k):
    """The k most frequent items, most frequent first; ties broken by first occurrence in `items`."""
    if not items:
        return []
    counts = {}
    first_idx = {}
    for i, x in enumerate(items):
        counts[x] = counts.get(x, 0) + 1
        if x not in first_idx:
            first_idx[x] = i
    unique_items = list(counts.keys())
    unique_items.sort(key=lambda x: (-counts[x], first_idx[x]))
    return unique_items[:k]


def max_sum_subarray_len_k(nums, k):
    """Maximum sum of a contiguous slice of length exactly k (None if k > len(nums) or k <= 0)."""
    if k <= 0 or k > len(nums):
        return None
    n = len(nums)
    current_sum = sum(nums[:k])
    max_sum = current_sum
    for i in range(1, n - k + 1):
        current_sum += nums[i + k - 1] - nums[i - 1]
        if current_sum > max_sum:
            max_sum = current_sum
    return max_sum
```