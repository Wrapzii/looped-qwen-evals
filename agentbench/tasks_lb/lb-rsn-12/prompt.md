On an island, knights always tell the truth and knaves always lie. Six inhabitants A-F each make one statement:

- A: "Exactly 2 of the six of us are knights."
- B: "F is a knight or C is a knight, but not both."
- C: "If D is a knight, then A is a knave."
- D: "If F is a knight, then C is a knave."
- E: "At least one of F and A is a knave."
- F: "C is a knave."

Determine each person's type (the solution is unique).

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"A": "knight|knave", "B": "...", "C": "...", "D": "...", "E": "...", "F": "..."}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.