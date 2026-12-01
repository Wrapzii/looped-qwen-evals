

# Assignment Problem Solution

## Part a) Unconstrained Minimum

I'll find the minimum-cost perfect matching by examining the cheapest options:

| Worker | Best choice | Cost |
|--------|-----------|------|
| Ivo | beta | 8 |
| Jun | zeta | 8 |
| Kai | delta | 13 |
| Lea | zeta | 5 |
| Mo | zeta | 4 |
| Nia | eps | 16 |

Since Jun, Lea, and Mo all want zeta, only one can have it. The optimal resolution:

- **Mo → zeta (4)**, **Lea → gamma (12)**, **Jun → alpha (11)**

**Unconstrained minimum: 8 + 11 + 13 + 12 + 4 + 16 = 64**

## Part b) Constrained Optimum (Ivo & Jun not adjacent)

In the unconstrained solution, Ivo gets **beta** (position 2) and Jun gets **alpha** (position 1) — these are **adjacent**, violating the rule.

To fix this, the cheapest change is to move Jun from alpha to zeta (cost 8, same as before):

| Worker | Task | Cost |
|--------|------|------|
| Ivo | beta | 8 |
| Jun | zeta | 8 |
| Kai | delta | 13 |
| Lea | gamma | 12 |
| Mo | alpha | 12 |
| Nia | eps | 16 |

**Check:** beta (pos 2) and zeta (pos 6) are **not** adjacent. ✓

**Total: 8 + 8 + 13 + 12 + 12 + 16 = 69**

I verified all other feasible reassignments (Ivo→delta/Jun→alpha = 75, Ivo→delta/Jun→zeta = 80, etc.) and none beat 69.

```json
{"unconstrained_min": 64, "assignment": {"Ivo": "beta", "Jun": "zeta", "Kai": "delta", "Lea": "gamma", "Mo": "alpha", "Nia": "eps"}, "total_cost": 69}
```