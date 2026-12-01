

```python
"""Array utilities (optimized implementations)."""

__all__ = ["count_pairs_within", "longest_unique_window", "top_k_frequent", "max_sum_subarray_len_k"]


def count_pairs_within(nums, k):
    """Number of index pairs i < j with |nums[i] - nums[j]| <= k."""
    a = sorted(nums)
    n = len(a)
    count = 0
    j = 0

    for i in range(n):
        if j < i + 1:
            j = i + 1
        while j < n and a[j] - a[i] <= k:
            j += 1
        count += j - i - 1

    return count


def longest_unique_window(seq):
    """(start, length) of the longest contiguous run with no repeated element; earliest start wins ties."""
    best_start = 0
    best_len = 0
    left = 0
    last = {}

    for i, x in enumerate(seq):
        prev = last.get(x)
        if prev is not None and prev >= left:
            left = prev + 1
        last[x] = i

        length = i - left + 1
        if length > best_len:
            best_start = left
            best_len = length

    return (best_start, best_len)


def top_k_frequent(items, k):
    """The k most frequent items, most frequent first; ties broken by first occurrence in `items`."""
    counts = {}
    first = {}
    order = 0

    for x in items:
        c = counts.get(x)
        if c is None:
            counts[x] = 1
            first[x] = order
            order += 1
        else:
            counts[x] = c + 1

    entries = [(-counts[x], first[x], x) for x in counts]
    entries.sort()
    return [x for _, _, x in entries[:k]]


def max_sum_subarray_len_k(nums, k):
    """Maximum sum of a contiguous slice of length exactly k (None if k > len(nums) or k <= 0)."""
    if k <= 0 or k > len(nums):
        return None

    current = sum(nums[:k])
    best = current

    for i in range(k, len(nums)):
        current += nums[i] - nums[i - k]
        if current > best:
            best = current

    return best
```