Estimate (no code execution is available). Each answer is scored against a tolerance given in brackets.

a) the number of decimal digits of 500!  [exact]
b) sum_{k=1}^{1,000,000} 1/sqrt(k)  [absolute error <= 0.01]
c) the smallest n with n! > 10^100  [exact]
d) probability that among 40 people with uniformly random birthdays (365 days) at least two share one  [abs error <= 0.002]
e) how many integers in 1..1,000,000 are squarefree  [relative error <= 0.05%]

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"a": <int>, "b": <number>, "c": <int>, "d": <number>, "e": <int>}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.