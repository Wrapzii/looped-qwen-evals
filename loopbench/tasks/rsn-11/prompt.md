Game: there are piles of stones. Players alternate; on a turn a player either removes 1, 3 or 4 stones from one pile, or splits one pile into two non-empty piles of DIFFERENT sizes. A player who cannot move loses.

For each starting position, who wins with perfect play ("first" or "second" player)?
- `p7`: piles [7]
- `p10`: piles [10]
- `p5_6`: piles [5, 6]
- `p8_9_11`: piles [8, 9, 11]
- `p2_2_13`: piles [2, 2, 13]

Also give the Sprague-Grundy value of a single pile of 12.

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"p7": "first|second", "p10": "...", "p5_6": "...", "p8_9_11": "...", "p2_2_13": "...", "grundy12": <int>}
```
