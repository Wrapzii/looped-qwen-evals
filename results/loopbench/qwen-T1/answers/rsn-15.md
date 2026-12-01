

Here are the hand-computed dynamic-programming results.

1. **Edit distance**  
   `PARALLELISM` and `PARABOLIC` share prefix `PARA`.  
   Suffixes: `LLELISM` vs `BOLIC`. DP gives distance **5**.

2. **LCS length**  
   `TRANSFORMER` vs `RECURRENT`. DP final value is **3**.

3. **LIS length and count**  
   For `[4, 9, 2, 7, 3, 8, 1, 6, 5, 10, 3, 11]`:

   | index | value | len | count |
   |---:|---:|---:|---:|
   | 1 | 4 | 1 | 1 |
   | 2 | 9 | 2 | 1 |
   | 3 | 2 | 1 | 1 |
   | 4 | 7 | 2 | 2 |
   | 5 | 3 | 2 | 1 |
   | 6 | 8 | 3 | 3 |
   | 7 | 1 | 1 | 1 |
   | 8 | 6 | 3 | 1 |
   | 9 | 5 | 3 | 1 |
   | 10 | 10 | 4 | 5 |
   | 11 | 3 | 2 | 2 |
   | 12 | 11 | 5 | 5 |

   So `lis = 5`, `n_lis = 5`.

4. **Coins**  
   Denominations `[1, 5, 12, 19]`, target `47`.

   - Minimum coins: **6**, e.g. `19 + 12 + 5 + 5 + 5 + 1 = 47`.
   - Greedy largest-first: `19 + 19 + 5 + 1 + 1 + 1 + 1 = 47`, so **7** coins.
   - Distinct multisets: count nonnegative solutions to  
     `19a + 12b + 5c + d = 47`.  
     Summing over `a = 0,1,2` gives `26 + 11 + 2 = 39`.

```json
{"edit": 5, "lcs": 3, "lis": 5, "n_lis": 5, "min_coins": 6, "greedy_coins": 7, "ways": 39}
```