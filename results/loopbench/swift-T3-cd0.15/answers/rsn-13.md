

Looking at this problem, I need to analyze 14 meeting intervals across 5 different metrics.

## Step-by-Step Solution

### 1. Minimum Rooms (Maximum Concurrent Overlap)

Tracking start/end events chronologically:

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
| 38 | end | 3 |
| 39 | start | 4 |
| ... | ... | ... |

**Maximum overlap = 5** → `rooms = 5`

### 2. Maximum Pairwise Non-Overlapping Meetings (Greedy by Earliest End)

Sorted by end time, greedily selecting:
- [20, 28) → end 28
- [32, 43) → end 43
- [47, 60) → end 60
- [60, 69) → end 69
- [78, 92) → end 92

**5 non-overlapping meetings** → `max_disjoint = 5`

### 3. Union Length (Time Covered by ≥1 Meeting)

Merging all sorted intervals: every consecutive pair overlaps, producing a single continuous block **[11, 95)**.

`union_len = 95 − 11 = 84`

### 4. Time Covered by ≥3 Simultaneous Meetings

Identifying all sub-intervals where the active count ≥ 3:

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
| [59,60) | 3 | 1 |
| [60,61) | 3 | 1 |
| [66,69) | 3 | 3 |
| [79,86) | 3 | 7 |

**Total = 49** → `cov3_len = 49`

### 5. Longest Gap with No Meeting

Since the union is the single continuous interval [11, 95) with no gaps, there is no uncovered time.

`longest_gap = 0`

```json
{"rooms": 5, "max_disjoint": 5, "union_len": 84, "cov3_len": 49, "longest_gap": 0}
```