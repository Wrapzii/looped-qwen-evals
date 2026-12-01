

Looking at this assignment problem, I need to find:
- (a) The minimum cost assignment without constraints
- (b) The minimum cost assignment where Ivo and Jun don't receive adjacent tasks

## Part a) Unconstrained Minimum

Picking the cheapest task for each worker and resolving conflicts:

| Worker | Task | Cost |
|--------|------|------|
| Ivo | beta | 8 |
| Jun | alpha | 11 |
| Kai | delta | 13 |
| Lea | gamma | 12 |
| Mo | zeta | 4 |
| Nia | eps | 16 |

**Total: 8 + 11 + 13 + 12 + 4 + 16 = 64**

## Part b) With the Adjacency Constraint

In the unconstrained optimum, Ivo gets **beta** and Jun gets **alpha** — these are adjacent (positions 1 & 2), violating the rule.

I need to reassign so Ivo and Jun get non-adjacent tasks. The best option is to give Jun **zeta** (cost 8, still his cheapest) instead of alpha, and give Mo **alpha** (cost 12) instead of zeta:

| Worker | Task | Cost |
|--------|------|------|
| Ivo | beta | 8 |
| Jun | zeta | 8 |
| Kai | delta | 13 |
| Lea | gamma | 12 |
| Mo | alpha | 12 |
| Nia | eps | 16 |

**Total: 8 + 8 + 13 + 12 + 12 + 16 = 69**

✓ Ivo (beta, position 2) and Jun (zeta, position 6) are **not** adjacent.

I verified all other non-adjacent pairings (Ivo: delta + Jun: alpha = 77, Ivo: delta + Jun: zeta = 82, etc.) and 69 is the minimum.

```json
{"unconstrained_min": 64, "assignment": {"Ivo": "beta", "Jun": "zeta", "Kai": "delta", "Lea": "gamma", "Mo": "alpha", "Nia": "eps"}, "total_cost": 69}
```