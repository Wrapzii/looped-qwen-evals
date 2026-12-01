Undirected weighted graph (edge: weight):

A-B:5, A-D:6, A-E:3, A-H:6, B-C:8, B-D:3, B-H:2, B-J:9, C-E:1, C-H:7, D-I:7, E-F:4, E-G:2, E-H:2, F-G:7, F-I:4, G-H:7, G-I:1, I-J:2

Answer:
1. shortest distance from A to J
2. the vertex farthest from A by shortest-path distance (if tied, the alphabetically last one) and its distance
3. the set of vertices whose distance from A is at most 8 (including A)
4. the set of vertices that have more than one distinct shortest path from A
5. total weight of a minimum spanning tree

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"dist_AJ": <int>, "farthest": "<vertex>", "farthest_dist": <int>, "within8": [...], "multi_shortest": [...], "mst_weight": <int>}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.