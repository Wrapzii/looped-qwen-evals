

Looking at this problem, I need to analyze 14 meeting intervals across 5 different metrics.

## 1. Minimum Rooms (Maximum Overlap)

Sweep-line through all start/end events:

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
| 39 | start | 4 |
| 43 | end | 3 |
| 45 | end | 2 |
| 46 | start | 3 |
| 47 | start | 4 |
| 50 | end | 3 |
| 58 | end | 2 |
| 59 | start | 3 |
| 60 | start/end | 3 |
| 61 | end | 2 |
| 66 | start | 3 |
| 69 | end | 2 |
| 76 | end | 1 |
| 78 | start | 2 |
| 79 | start | 3 |
| 86 | end | 2 |
| 92 | end | 1 |
| 95 | end | 0 |

**Max overlap = 5** → rooms = 5

## 2. Maximum Non-Overlapping Meetings (Greedy by Earliest End)

Sorted by end: [20,28)→[32,43)→[47,60)→[60,69)→[78,92)

All compatible (each start ≥ previous end). **Answer = 5**

## 3. Union Length

Merging all sorted intervals: every consecutive pair overlaps, producing one continuous block **[11, 95)**.

Length = 95 − 11 = **84**

## 4. Time Covered by ≥ 3 Meetings

From the sweep, segments where count ≥ 3:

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

Total = 6+2+4+1+2+3+1+4+2+1+3+8+1+1+3+7 = **49**

## 5. Longest Gap

Since the union is the single continuous interval [11, 95) with no breaks, there is **no gap**.

```json
{"rooms": 5, "max_disjoint": 5, "union_len": 84, "cov3_len": 49, "longest_gap": 0}
```