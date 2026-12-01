

Looking at this problem, I need to analyze 14 meetings as half-open intervals and compute 5 metrics.

## 1. Minimum Rooms (Maximum Concurrent Overlap)

Using a sweep line over all start/end events, tracking the count of active meetings:

| Time | Event | Count |
|------|-------|-------|
| 11 | start | 1 |
| 19 | start | 2 |
| 20 | start | 3 |
| 26 | start | **4** |
| 28 | end | 3 |
| 32 | start | 4 |
| 33 | start | **5** |
| 35 | end | 4 |
| ... | ... | ... |

Maximum concurrency = **5** (at time 33, meetings [11,35), [19,38), [26,50), [32,43), [33,45) all overlap)

## 2. Maximum Pairwise Non-Overlapping Meetings (Activity Selection)

Greedy by earliest end time:
- Pick [20,28) → next must start ≥ 28
- Pick [32,43) → next must start ≥ 43
- Pick [47,60) → next must start ≥ 60
- Pick [60,69) → next must start ≥ 69
- Pick [78,92) → next must start ≥ 92

Result: **5** meetings

## 3. Union Length

Merging all intervals sequentially:
[11,35) ∪ [19,38) ∪ [20,28) ∪ [26,50) ∪ ... → **[11, 95)**

Union length = 95 − 11 = **84**

## 4. Time Covered by ≥ 3 Meetings

Sweep line, summing segments where count ≥ 3:

| Segment | Count | Length |
|---------|-------|--------|
| [20,26) | 3 | 6 |
| [26,28) | 4 | 2 |
| [28,32) | 3 | 4 |
| [32,33) | 4 | 1 |
| [33,35) | 5 | 2 |
| [35,38) | 4 | 3 |
| [38,39) | 3 | 1 |
| [39,43) | 4 | 4 |
| [43,45) | 3 | 2 |
| [46,47) | 3 | 1 |
| [47,50) | 4 | 3 |
| [50,58) | 3 | 8 |
| [59,61) | 3 | 2 |
| [66,69) | 3 | 3 |
| [79,86) | 3 | 7 |

Total = **49**

## 5. Longest Gap

The union is the single continuous interval [11, 95) with no gaps.

Longest gap = **0**

```json
{"rooms": 5, "max_disjoint": 5, "union_len": 84, "cov3_len": 49, "longest_gap": 0}
```