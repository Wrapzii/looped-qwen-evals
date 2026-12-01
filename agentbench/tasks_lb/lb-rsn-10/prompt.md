A token moves on positions 0..6. Positions 0 and 6 end the game. From any position 1-5, each step it moves +1 with probability 2/5, -1 with probability 2/5, and otherwise (probability 1/5) stays put - except at position 3, where that 1/5 instead sends it straight to position 0 (a trapdoor).

Starting at position 2:
a) the probability of ending at 6
b) the expected number of steps until the game ends
c) also: starting at position 5, the probability of ending at 6

Give exact reduced fractions.

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"p_win_from2": "p/q", "expected_steps_from2": "p/q", "p_win_from5": "p/q"}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.