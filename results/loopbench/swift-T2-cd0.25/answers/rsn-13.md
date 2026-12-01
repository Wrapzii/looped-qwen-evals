

Looking at this problem, I need to analyze 14 meeting intervals for 5 different metrics.

## Step-by-step Solution

**1. Minimum rooms (max simultaneous overlap):**

Tracking start (+1) and end (-1) events in chronological order:
- 11→1, 19→2, 20→3, 26→4, 28→3, 32→4, **33→5**, 35→4, 38→3, 39→4, 43→3, 45→2, ...

Peak overlap = **5** (at time 33–35, meetings D, E, F, G, and one other are active)

**2. Maximum non-overlapping meetings (greedy by earliest end):**

Sorted by end: [20,28)→[32,43)→[47,60)→[60,69)→[78,92) = **5 meetings**

**3. Union length:**

Merging all sorted intervals: they all chain together into one continuous block [11, 95).
Length = 95 − 11 = **84**

**4. Time covered by ≥ 3 meetings:**

Identifying sub-intervals where count ≥ 3:

| Segment | Length |
|---------|--------|
| [20,26) | 6 |
| [26,28) | 2 |
| [28,32) | 4 |
| [32,33) | 1 |
| [33,35) | 2 |
| [35,38) | 3 |
| [38,39) | 1 |
| [39,43) | 4 |
| [43,45) | 2 |
| [46,47) | 1 |
| [47,50) | 3 |
| [50,58) | 8 |
| [59,60) | 1 |
| [60,61) | 1 |
| [66,69) | 3 |
| [79,86) | 7 |

Total = **49**

**5. Longest gap with no meeting:**

Since all intervals merge into the single continuous block [11, 95), there are no gaps.

Longest gap = **0**

```json
{"rooms": 5, "max_disjoint": 5, "union_len": 84, "cov3_len": 49, "longest_gap": 0}
```