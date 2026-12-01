You maintain the Python module `fastarr.py` shown below.

## Change request

These functions are correct but far too slow for production inputs (n up to 200,000; values up to 10^9 in
magnitude). Rewrite them so each call on such inputs finishes well under one second in CPython, with identical results
(including tie-breaking and the exact return types). Hidden tests enforce a per-test time limit.

## Current `fastarr.py`

```python
"""Array utilities (reference implementations)."""

__all__ = ["count_pairs_within", "longest_unique_window", "top_k_frequent", "max_sum_subarray_len_k"]


def count_pairs_within(nums, k):
    """Number of index pairs i < j with |nums[i] - nums[j]| <= k."""
    n = len(nums)
    c = 0
    for i in range(n):
        for j in range(i + 1, n):
            if abs(nums[i] - nums[j]) <= k:
                c += 1
    return c


def longest_unique_window(seq):
    """(start, length) of the longest contiguous run with no repeated element; earliest start wins ties."""
    best = (0, 0)
    for i in range(len(seq)):
        seen = set()
        j = i
        while j < len(seq) and seq[j] not in seen:
            seen.add(seq[j])
            j += 1
        if j - i > best[1]:
            best = (i, j - i)
    return best


def top_k_frequent(items, k):
    """The k most frequent items, most frequent first; ties broken by first occurrence in `items`."""
    uniq = []
    for x in items:
        if x not in uniq:
            uniq.append(x)
    counts = [(items.count(x), -uniq.index(x), x) for x in uniq]
    counts.sort(reverse=True)
    return [x for _, _, x in counts[:k]]


def max_sum_subarray_len_k(nums, k):
    """Maximum sum of a contiguous slice of length exactly k (None if k > len(nums) or k <= 0)."""
    if k <= 0 or k > len(nums):
        return None
    return max(sum(nums[i:i + k]) for i in range(len(nums) - k + 1))
```

## What to return

Return the COMPLETE updated `fastarr.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import fastarr`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.