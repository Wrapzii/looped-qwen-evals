Meetings as half-open intervals [start, end) in minutes:

[11, 35), [19, 38), [20, 28), [26, 50), [32, 43), [33, 45), [39, 58), [46, 61), [47, 60), [59, 76), [60, 69), [66, 86), [78, 92), [79, 95)

Compute:
1. the minimum number of rooms needed to host all meetings
2. the maximum number of pairwise non-overlapping meetings
3. the total length of time covered by at least one meeting
4. the total length of time covered by at least three meetings simultaneously
5. the length of the longest gap between the first start and the last end during which no meeting runs (0 if none)

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"rooms": <int>, "max_disjoint": <int>, "union_len": <int>, "cov3_len": <int>, "longest_gap": <int>}
```
