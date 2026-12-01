

Looking at this problem, I need to analyze 14 meetings as half-open intervals and compute five metrics.

## 1. Minimum Rooms (Maximum Concurrency)

Tracking the number of active meetings at each event point:

| Time | Event | Active Count |
|------|-------|-------------|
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

**Maximum = 5** (at t=33–35)

## 2. Maximum Non-Overlapping Meetings (Greedy by End Time)

Selecting: [20,28) → [32,43) → [47,60) → [60,69) → [78,92)

All satisfy the non-overlap constraint (next start ≥ current end). **Answer: 5**

## 3. Union Length

Merging all intervals yields a single continuous block **[11, 95)** → length = **84**

## 4. Time Covered by ≥3 Meetings

Summing all sub-intervals where concurrency ≥ 3:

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

**Total = 49**

## 5. Longest Gap

The union [11, 95) is fully continuous with no gaps. **Answer: 0**

```json
{"rooms": 5, "max_disjoint": 5, "union_len": 84, "cov3_len": 49, "longest_gap": 0}
```