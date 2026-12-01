

# Assignment Problem Solution

## Part (a): Minimum Total Cost (Ignoring Extra Rule)

Using the Hungarian algorithm / systematic search, the optimal unconstrained assignment is:

| Worker | Task | Cost |
|--------|------|------|
| Ivo | beta | 8 |
| Jun | alpha | 11 |
| Kai | delta | 13 |
| Lea | gamma | 12 |
| Mo | zeta | 4 |
| Nia | eps | 16 |

**Minimum total cost = 8 + 11 + 13 + 12 + 4 + 16 = 64**

## Part (b): Optimal Assignment Obeying the Extra Rule

The rule forbids Ivo and Jun from receiving adjacent columns (alpha-beta, beta-gamma, gamma-delta, delta-eps, eps-zeta).

In the 64-cost solution, Ivo→beta and Jun→alpha are **adjacent**, so it's invalid.

The best valid assignment is:

| Worker | Task | Cost |
|--------|------|------|
| Ivo | beta | 8 |
| Jun | zeta | 8 |
| Kai | delta | 13 |
| Lea | gamma | 12 |
| Mo | alpha | 12 |
| Nia | eps | 16 |

- Ivo is at **beta** (position 2), Jun is at **zeta** (position 6) → **not adjacent** ✓
- All six tasks are distinct ✓

**Total cost = 8 + 8 + 13 + 12 + 12 + 16 = 69**

```json
{"unconstrained_min": 64, "assignment": {"Ivo": "beta", "Jun": "zeta", "Kai": "delta", "Lea": "gamma", "Mo": "alpha", "Nia": "eps"}, "total_cost": 69}
```