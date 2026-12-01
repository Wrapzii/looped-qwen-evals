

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
    for i in range(n):
        # Find the largest j > i such that s[j] - s[i] <= k
        # Since s is sorted, s[j] - s[i] is increasing in j.
        # We can use a moving pointer or binary search.
        # Two-pointer approach: for each i, extend j as far as possible.
        # Actually, a simpler approach: for each i, count how many elements
        # in s[i+1:] are <= s[i] + k.
        # Using bisect:
        import bisect
        # Number of elements in s[i+1:] that are <= s[i] + k
        # = bisect_right(s, s[i] + k) - (i + 1)
        c += bisect.bisect_right(s, s[i] + k) - (i + 1)
    return c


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
        
        current_len = right - left + 1
        if current_len > best_len:
            best_len = current_len
            best_start = left
    
    return (best_start, best_len)


def top_k_frequent(items, k):
    """The k most frequent items, most frequent first; ties broken by first occurrence in `items`."""
    if not items:
        return []
    
    # Count frequencies and track first occurrence index
    counts = {}
    first_idx = {}
    
    for i, x in enumerate(items):
        if x not in counts:
            counts[x] = 0
            first_idx[x] = i
        counts[x] += 1
    
    # Sort by (-count, first_index)
    uniq = list(counts.keys())
    uniq.sort(key=lambda x: (-counts[x], first_idx[x]))
    
    return uniq[:k]


def max_sum_subarray_len_k(nums, k):
    """Maximum sum of a contiguous slice of length exactly k (None if k > len(nums) or k <= 0)."""
    n = len(nums)
    if k <= 0 or k > n:
        return None
    
    # Compute sum of first window
    current_sum = sum(nums[:k])
    max_sum = current_sum
    
    # Slide the window
    for i in range(1, n - k + 1):
        current_sum += nums[i + k - 1] - nums[i - 1]
        if current_sum > max_sum:
            max_sum = current_sum
    
    return max_sum
```