Assign each of six workers to a different task (one task each). Costs:

| | alpha | beta | gamma | delta | eps | zeta |
|---|---|---|---|---|---|---|
| Ivo | 21 | 8 | 23 | 10 | 29 | 29 |
| Jun | 11 | 18 | 23 | 20 | 19 | 8 |
| Kai | 23 | 22 | 19 | 13 | 24 | 19 |
| Lea | 18 | 17 | 12 | 24 | 23 | 5 |
| Mo | 12 | 16 | 12 | 19 | 18 | 4 |
| Nia | 26 | 22 | 26 | 24 | 16 | 29 |

Extra rule: Ivo and Jun must not get tasks that are adjacent in the column order above (e.g. beta and gamma are adjacent; zeta and alpha are not).

a) What is the minimum total cost ignoring the extra rule?
b) Give an optimal assignment obeying the extra rule and its total cost.

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"unconstrained_min": <int>, "assignment": {"Ivo": "<task>", ...}, "total_cost": <int>}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.