

```python
"""Array utilities (optimized implementations)."""

__all__ = ["count_pairs_within", "longest_unique_window", "top_k_frequent", "max_sum_subarray_len_k"]


def count_pairs_within(nums, k):
    """Number of index pairs i < j with |nums[i] - nums[j]| <= k."""
    n = len(nums)
    if n < 2 or k < 0:
        return 0

    arr = sorted(nums)
    c = 0
    r = 0

    for l in range(n):
        if r < l:
            r = l
        while r + 1 < n and arr[r + 1] - arr[l] <= k:
            r += 1
        c += r - l

    return c


def longest_unique_window(seq):
    """(start, length) of the longest contiguous run with no repeated element; earliest start wins ties."""
    best_start = 0
    best_len = 0
    left = 0
    last = {}

    for right, x in enumerate(seq):
        prev = last.get(x)
        if prev is not None and prev >= left:
            left = prev + 1
        last[x] = right

        length = right - left + 1
        if length > best_len:
            best_len = length
            best_start = left

    return (best_start, best_len)


def top_k_frequent(items, k):
    """The k most frequent items, most frequent first; ties broken by first occurrence in `items`."""
    if k == 0 and isinstance(k, int):
        return []

    try:
        counts = {}
        first = {}
        get = counts.get

        for i, x in enumerate(items):
