

# Assignment Problem Solution

## Part (a): Unconstrained Minimum

Using the Hungarian algorithm on the cost matrix:

**Row-reduced matrix** (subtract each row's minimum):

| | alpha | beta | gamma | delta | eps | zeta |
|---|---|---|---|---|---|---|
| Ivo | 13 | 0 | 15 | 2 | 21 | 21 |
| Jun | 3 | 10 | 15 | 12 | 11 | 0 |
| Kai | 10 | 9 | 6 | 0 | 11 | 6 |
| Lea | 13 | 12 | 7 | 19 | 18 | 0 |
| Mo | 8 | 12 | 8 | 15 | 14 | 0 |
| Nia | 10 | 6 | 10 | 8 | 0 | 13 |

After column reduction and one iteration of adjustment (minimum uncovered value = 1), a perfect matching of zeros emerges:

- Ivo → **beta** (8), Jun → **alpha** (11), Kai → **delta** (13), Lea → **gamma** (12), Mo → **zeta** (4), Nia → **eps** (16)

**Unconstrained minimum = 8 + 11 + 13 + 12 + 4 + 16 = 64**

## Part (b): Optimal Assignment with Adjacency Constraint

The unconstrained optimum assigns Ivo → beta (position 2) and Jun → alpha (position 1), which are **adjacent** — violating the rule.

I need the cheapest valid (Ivo, Jun) pair. Testing all non-adjacent combinations and solving the remaining 4×4 sub-problem for each, the best is:

| Worker | Task | Cost |
|--------|------|------|
| Ivo | beta | 8 |
| Jun | zeta | 8 |
| Kai | delta | 13 |
| Lea | gamma | 12 |
| Mo | alpha | 12 |
| Nia | eps | 16 |

- Ivo (beta, pos 2) and Jun (zeta, pos 6) are **not adjacent** ✓
- All six tasks are distinct ✓

**Total = 8 + 8 + 13 + 12 + 12 + 16 = 69**

```json
{"unconstrained_min": 64, "assignment": {"Ivo": "beta", "Jun": "zeta", "Kai": "delta", "Lea": "gamma", "Mo": "alpha", "Nia": "eps"}, "total_cost": 69}
```