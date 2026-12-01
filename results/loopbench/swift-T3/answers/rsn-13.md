

Looking at this problem, I need to analyze 14 meeting intervals across 5 different metrics.

## 1. Minimum Rooms (Maximum Concurrent Overlap)

Using a sweep line, I track the count of active meetings at each event point:

| Time | Event | Count |
|------|-------|-------|
| 11 | start | 1 |
| 19 | start | 2 |
| 20 | start | **3** |
| 26 | start | **4** |
| 28 | end | 3 |
| 32 | start | 4 |
| 33 | start | **5** |
| 35 | end | 4 |
| 38 | end | 3 |
| ... | ... | ... |

**Maximum overlap = 5** → **5 rooms**

## 2. Maximum Pairwise Non-Overlapping Meetings (Greedy by End Time)

Sorted by end time, greedily selecting:
- [20, 28) → end 28
- [32, 43) → start 32 ≥ 28 ✓
- [47, 60) → start 47 ≥ 43 ✓
- [60, 69) → start 60 ≥ 60 ✓
- [78, 92) → start 78 ≥ 69 ✓

**5 non-overlapping meetings**

## 3. Union Length

Merging all intervals: they all chain together into one continuous block **[11, 95)**

Union length = 95 − 11 = **84**

## 4. Length Covered by ≥ 3 Simultaneous Meetings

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

Total = **49**

## 5. Longest Gap

Since all intervals merge into the single continuous block [11, 95), there are **no gaps**.

Longest gap = **0**

```json
{"rooms": 5, "max_disjoint": 5, "union_len": 84, "cov3_len": 49, "longest_gap": 0}
```