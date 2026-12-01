One machine must process 8 jobs, one at a time, without idle time or preemption, starting at time 0. A job finishing at time C with due date d and weight w costs w * max(0, C - d). Find a sequence that minimises the total cost.

| job | processing time | due | weight |
|---|---|---|---|
| J1 | 3 | 18 | 4 |
| J2 | 7 | 14 | 4 |
| J3 | 8 | 11 | 4 |
| J4 | 8 | 21 | 2 |
| J5 | 6 | 21 | 2 |
| J6 | 8 | 5 | 1 |
| J7 | 4 | 23 | 4 |
| J8 | 2 | 9 | 2 |

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"order": ["J..", ...], "total_cost": <int>}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.