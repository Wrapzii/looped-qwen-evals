

# Assignment Problem Solution

## Part a) Unconstrained Minimum

I need to assign each worker to a unique task minimizing total cost.

The cheapest choices per worker are:
- Ivo: beta (8)
- Jun: zeta (8)
- Kai: delta (13)
- Lea: zeta (5)
- Mo: zeta (4)
- Nia: eps (16)

Since Jun, Lea, and Mo all want zeta, I resolve the conflict by giving zeta to Mo (cheapest at 4), then Lea gets gamma (12), and Jun gets alpha (11).

**Optimal unconstrained assignment:**
| Worker | Task | Cost |
|--------|------|------|
| Ivo | beta | 8 |
| Jun | alpha | 11 |
| Kai | delta | 13 |
| Lea | gamma | 12 |
| Mo | zeta | 4 |
| Nia | eps | 16 |

**Total: 64**

## Part b) With the Adjacency Constraint

In the unconstrained solution, Ivo gets **beta** and Jun gets **alpha** — these are adjacent (positions 1 & 2), violating the rule.

I need to reassign so Ivo and Jun are NOT on adjacent columns. The best fix: give Jun **zeta** (cost 8, same as alpha's 11... actually cheaper!) and move Mo to **alpha** (cost 12).

**Optimal constrained assignment:**
| Worker | Task | Cost |
|--------|------|------|
| Ivo | beta | 8 |
| Jun | zeta | 8 |
| Kai | delta | 13 |
| Lea | gamma | 12 |
| Mo | alpha | 12 |
| Nia | eps | 16 |

**Total: 69**

Verification: Ivo (beta, position 2) and Jun (zeta, position 6) are **not** adjacent. ✓

```json
{"unconstrained_min": 64, "assignment": {"Ivo": "beta", "Jun": "zeta", "Kai": "delta", "Lea": "gamma", "Mo": "alpha", "Nia": "eps"}, "total_cost": 69}
```