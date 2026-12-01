

```python
"""Array utilities (optimized implementations)."""

__all__ = [
    "count_pairs_within",
    "longest_unique_window",
    "top_k_frequent",
    "max_sum_subarray_len_k",
]


def count_pairs_within(nums, k):
    """Number of index pairs i < j with |nums[i] - nums[j]| <= k."""
    n = len(nums)
    if n < 2:
        return 0
    s = sorted(nums)
    c = 0
    j = 0
    for i in range(n):
        if j < i + 1:
            j = i + 1
        while j < n and s[j] - s[i] <= k:
            j += 1
        c += j - i - 1
    return c


def longest_unique_window(seq):
    """(start, length) of the longest contiguous run with no repeated element; earliest start wins ties."""
    n = len(seq)
    if n == 0:
        return (0, 0)
    best_start = 0
    best_len = 0
    seen = set()
    left = 0
    for right in range(n):
        x = seq[right]
        while x in seen:
            seen.remove(seq[left])
            left += 1
        seen.add(x)
        length = right - left + 1
        if length > best_len:
            best_len = length
            best_start = left
    return (best_start, best_len)


def top_k_frequent(items, k):
    """The k most frequent items, most frequent first; ties broken by first occurrence in `items`."""
    if not items:
        return []
    counts = {}
    first_index = {}
    for i, x in enumerate(items):
        if x not in counts:
            counts[x] = 0
            first_index[x] = i
        counts[x] += 1
    ranked = sorted(counts.keys(), key=lambda x: (-counts[x], first_index[x]))
    return ranked[:k]


def max_sum_subarray_len_k(nums, k):
    """Maximum sum of a contiguous slice of length exactly k (None if k > len(nums) or k <= 0)."""
    n = len(nums)
    if k <= 0 or k > n:
        return None
    current = sum(nums[:k])
    best = current
    for i in range(1, n - k + 1):
        current += nums[i + k - 1] - nums[i - 1]
        if current > best:
            best = current
    return best
```