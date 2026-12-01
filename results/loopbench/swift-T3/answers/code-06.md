

```python
"""Array utilities (optimized implementations)."""

__all__ = ["count_pairs_within", "longest_unique_window", "top_k_frequent", "max_sum_subarray_len_k"]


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
    best = (0, 0)
    seen = set()
    start = 0
    for end in range(n):
        while seq[end] in seen:
            seen.remove(seq[start])
            start += 1
        seen.add(seq[end])
        length = end - start + 1
        if length > best[1]:
            best = (start, length)
    return best


def top_k_frequent(items, k):
    """The k most frequent items, most frequent first; ties broken by first occurrence in `items`."""
    if not items:
        return []
    counts = {}
    first_idx = {}
    for i, x in enumerate(items):
        if x in counts:
            counts[x] += 1
        else:
            counts[x] = 1
            first_idx[x] = i
    uniq = list(first_idx.keys())
    uniq.sort(key=lambda x: (-counts[x], first_idx[x]))
    return uniq[:k]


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