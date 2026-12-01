Compute by hand (dynamic programming welcome):

1. `edit`: Levenshtein distance (unit insert/delete/substitute) between PARALLELISM and PARABOLIC
2. `lcs`: length of the longest common subsequence of TRANSFORMER and RECURRENT
3. `lis` and `n_lis`: length of the longest strictly increasing subsequence of [4, 9, 2, 7, 3, 8, 1, 6, 5, 10, 3, 11], and the number of such subsequences of that maximum length (counted by index positions)
4. `min_coins`: fewest coins from denominations [1, 5, 12, 19] (unlimited supply) summing to 47; `greedy_coins`: how many coins the largest-first greedy method uses; `ways`: number of distinct multisets of coins summing to 47

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"edit": <int>, "lcs": <int>, "lis": <int>, "n_lis": <int>, "min_coins": <int>, "greedy_coins": <int>, "ways": <int>}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.