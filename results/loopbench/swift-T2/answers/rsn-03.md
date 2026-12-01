

# Assignment Problem Solution

## Part a) Unconstrained Minimum

I need to find the minimum-cost perfect matching. The cheapest choices per worker are:
- Ivo → beta (8), Jun → zeta (8), Kai → delta (13), Lea → zeta (5), Mo → zeta (4), Nia → eps (16)

Since zeta is triple-booked, I assign it to Mo (cheapest at 4), giving Lea → gamma (12) and Jun → alpha (11).

**Unconstrained minimum: 8 + 11 + 13 + 12 + 4 + 16 = 64**

## Part b) With Adjacency Constraint

The 64-solution gives Ivo → beta and Jun → alpha, which are **adjacent** (positions 1 & 2). This violates the rule.

I need the cheapest valid (Ivo, Jun) pair where their tasks are non-adjacent:

| Ivo | Jun | Cost | Valid? |
|-----|-----|------|--------|
| beta | zeta | 8+8=16 | ✓ (pos 2 & 6) |
| delta | zeta | 10+8=18 | ✓ |
| beta | eps | 8+19=27 | ✓ |
| beta | delta | 8+20=28 | ✓ |

The cheapest valid pair is **Ivo → beta, Jun → zeta** (cost 16).

Remaining tasks {alpha, gamma, delta, eps} for {Kai, Lea, Mo, Nia}:

| | alpha | gamma | delta | eps |
|---|---|---|---|---|
| Kai | 23 | 19 | **13** | 24 |
| Lea | 18 | **12** | 24 | 23 |
| Mo | **12** | 12 | 19 | 18 |
| Nia | 26 | 26 | 24 | **16** |

Optimal: Kai→delta(13), Lea→gamma(12), Mo→alpha(12), Nia→eps(16) = 53

**Total: 16 + 53 = 69**

```json
{"unconstrained_min": 64, "assignment": {"Ivo": "beta", "Jun": "zeta", "Kai": "delta", "Lea": "gamma", "Mo": "alpha", "Nia": "eps"}, "total_cost": 69}
```