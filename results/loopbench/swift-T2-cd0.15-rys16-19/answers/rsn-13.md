

Looking at this problem, I need to analyze 14 meetings as half-open intervals.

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
| 60 | start+end | 3 |
| 61 | end | 2 |
| 66 | start | 3 |
| 69 | end | 2 |
| 76 | end | 1 |
| 78 | start | 2 |
| 79 | start | 3 |
| 86 | end | 2 |
| 92 | end | 1 |
| 95 | end | 0 |

**Maximum = 5** (at t=33 to t=35)

## 2. Maximum Non-Overlapping Meetings (Greedy by End Time)

Selecting: [20,28) → [32,43) → [47,60) → [60,69) → [78,92)

All satisfy the non-overlap constraint (next start ≥ current end). **Answer: 5**

## 3. Union Length

Merging all intervals yields a single continuous block **[11, 95)** = **84 minutes**

## 4. Time Covered by ≥3 Meetings

Summing all sub-intervals where count ≥ 3:
- [20,38): 18 min (count 3→4→3→4→5→4→3)
- [39,45): 6 min (count 4→3)
- [46,58): 12 min (count 3→4→3)
- [59,61): 2 min (count 3)
- [66,69): 3 min (count 3)
- [79,86): 7 min (count 3)

Total: 18 + 6 + 12 + 2 + 3 + 7 = **49**

## 5. Longest Gap

The union is the single continuous interval [11, 95) with **no gaps**.

**Answer: 0**

```json
{"rooms": 5, "max_disjoint": 5, "union_len": 84, "cov3_len": 49, "longest_gap": 0}
```