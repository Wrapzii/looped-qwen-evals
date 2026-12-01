

Looking at this problem, I need to work through each computation carefully.

## Setup

Meetings: [11,35), [19,38), [20,28), [26,50), [32,43), [33,45), [39,58), [46,61), [47,60), [59,76), [60,69), [66,86), [78,92), [79,95)

## 1. Minimum Rooms (Max Overlap)

Sweep line tracking active count:
- t=11→1: t=19→2: t=20→3: t=26→**4**: t=28→3: t=32→4: t=33→**5**: t=35→4: t=38→3: t=39→4: t=43→3: t=45→2: t=46→3: t=47→4: t=50→3: t=58→2: t=59→3: t=60→3: t=61→2: t=66→3: t=69→2: t=76→1: t=78→2: t=79→3: t=86→2: t=92→1: t=95→0

**Max = 5** (at t=33–35)

## 2. Maximum Non-Overlapping Meetings (Greedy by End Time)

Sorted by end: [20,28), [11,35), [19,38), [32,43), [33,45), [26,50), [39,58), [47,60), [46,61), [60,69), [59,76), [66,86), [78,92), [79,95)

Greedy picks: [20,28) → [32,43) → [47,60) → [60,69) → [78,92) = **5**

## 3. Union Length

Merging all intervals: everything chains together into **[11, 95)** → length = **84**

## 4. Length Covered by ≥ 3 Meetings

Segments where count ≥ 3:
| Segment | Count | Length |
|---|---|---|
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

Total = 6+2+4+1+2+3+1+4+2+1+3+8+2+3+7 = **49**

## 5. Longest Gap

The union is the single continuous interval [11, 95) — no gaps exist.

**Longest gap = 0**

```json
{"rooms": 5, "max_disjoint": 5, "union_len": 84, "cov3_len": 49, "longest_gap": 0}
```