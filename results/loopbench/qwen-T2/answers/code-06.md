

```python
"""Array utilities (reference implementations)."""

__all__ = ["count_pairs_within", "longest_unique_window", "top_k_frequent", "max_sum_subarray_len_k"]


def count_pairs_within(nums, k):
    """Number of index pairs i < j with |nums[i] - nums[j]| <= k."""
    n = len(nums)
    if n < 2:
        return 0
    sorted_nums = sorted(nums)
    c = 0
    for i in range(n):
        # Count j > i such that sorted_nums[j] - sorted_nums[i] <= k
        # i.e., sorted_nums[j] <= sorted_nums[i] + k
        # Use bisect_right to find the first index > sorted_nums[i] + k
        # The number of valid j is (right - i - 1)
        target = sorted_nums[i] + k
        # Find the rightmost index where value <= target
        # bisect_right returns the insertion point to the right of equal elements
        # So bisect_right(sorted_nums, target) gives the first index with value > target
        # Valid j are in range (i+1, right-1), count = right - i - 1
        # Use bisect_right from bisect module
        import bisect
        right = bisect.bisect_right(sorted_nums, target)
        c += right - i - 1
    return c


def longest_unique_window(seq):
    """(start, length) of the longest contiguous run with no repeated element; earliest start wins ties."""
    n = len(seq)
    if n == 0:
        return (0, 0)
    best = (0, 0)
    last_seen = {}
    start = 0
    for i in range(n):
        x = seq[i]
        if x in last_seen and last_seen[x] >= start:
            start = last_seen[x] + 1
        last_seen[x] = i
        length = i - start + 1
        if length > best[1]:
            best = (start, length)
    return best


def top_k_frequent(items, k):
    """The k most frequent items, most frequent first; ties broken by first occurrence in `items`."""
    if not items:
        return []
    if k <= 0:
        return []
    # Count frequencies and track first occurrence index
    counts = {}
    first_index = {}
    for i, x in enumerate(items):
        if x not in counts:
            counts[x] = 0
            first_index[x] = i
        counts[x] += 1
    # Sort by (-count, first_index)
    uniq = list(counts.keys())
    uniq.sort(key=lambda x: (-counts[x], first_index[x]))
    return uniq[:k]


def max_sum_subarray_len_k(nums, k):
    """Maximum sum of a contiguous slice of length exactly k (None if k > len(nums) or k <= 0)."""
    if k <= 0 or k > len(nums):
        return None
    n = len(nums)
    # Compute initial window sum
    current_sum = sum(nums[:k])
    best = current_sum
    for i in range(1, n - k + 1):
        current_sum += nums[i + k - 1] - nums[i - 1]
        if current_sum > best:
            best = current_sum
    return best
```