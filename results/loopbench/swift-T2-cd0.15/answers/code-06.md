

```python
"""Array utilities (reference implementations)."""

__all__ = ["count_pairs_within", "longest_unique_window", "top_k_frequent", "max_sum_subarray_len_k"]


def count_pairs_within(nums, k):
    """Number of index pairs i < j with |nums[i] - nums[j]| <= k."""
    n = len(nums)
    if n < 2:
        return 0
    sorted_nums = sorted(nums)
    from bisect import bisect_right
    c = 0
    for i in range(n):
        # Count elements in sorted_nums[i+1:] that are <= sorted_nums[i] + k
        # and >= sorted_nums[i] - k
        # Since sorted_nums is sorted, we just need to find the rightmost index
        # where value <= sorted_nums[i] + k
        # All elements from i+1 to that index are within k (since they're >= sorted_nums[i] >= sorted_nums[i] - k)
        upper = sorted_nums[i] + k
        # Find rightmost position where value <= upper
        # bisect_right gives insertion point, so subtract 1 for last valid index
        r = bisect_right(sorted_nums, upper)
        # Elements from i+1 to r-1 are valid
        c += max(0, r - i - 1)
    return c


def longest_unique_window(seq):
    """(start, length) of the longest contiguous run with no repeated element; earliest start wins ties."""
    n = len(seq)
    if n == 0:
        return (0, 0)
    
    best_start = 0
    best_len = 0
    last_seen = {}
    left = 0
    
    for right in range(n):
        val = seq[right]
        if val in last_seen and last_seen[val] >= left:
            left = last_seen[val] + 1
        last_seen[val] = right
        
        curr_len = right - left + 1
        if curr_len > best_len:
            best_len = curr_len
            best_start = left
    
    return (best_start, best_len)


def top_k_frequent(items, k):
    """The k most frequent items, most frequent first; ties broken by first occurrence in `items`."""
    if not items:
        return []
    
    # Count frequencies
    counts = {}
    first_index = {}
    
    for i, x in enumerate(items):
        if x not in counts:
            counts[x] = 0
            first_index[x] = i
        counts[x] += 1
    
    # Sort by (-count, first_index)
    uniq = list(first_index.keys())
    uniq.sort(key=lambda x: (-counts[x], first_index[x]))
    
    return uniq[:k]


def max_sum_subarray_len_k(nums, k):
    """Maximum sum of a contiguous slice of length exactly k (None if k > len(nums) or k <= 0)."""
    if k <= 0 or k > len(nums):
        return None
    
    n = len(nums)
    # Compute initial window sum
    current_sum = sum(nums[:k])
    max_sum = current_sum
    
    for i in range(1, n - k + 1):
        current_sum += nums[i + k - 1] - nums[i - 1]
        if current_sum > max_sum:
            max_sum = current_sum
    
    return max_sum
```