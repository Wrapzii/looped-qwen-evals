

# Assignment Problem Solution

## Part a) Unconstrained Minimum

Using the Hungarian algorithm / systematic search, the cheapest assignment is:

| Worker | Task | Cost |
|--------|------|------|
| Ivo | beta | 8 |
| Jun | alpha | 11 |
| Kai | delta | 13 |
| Lea | gamma | 12 |
| Mo | zeta | 4 |
| Nia | eps | 16 |

**Unconstrained minimum = 64**

## Part b) Optimal Assignment with Adjacency Rule

The unconstrained solution has Ivo→beta and Jun→alpha, which are **adjacent** (positions 1 & 2), violating the rule.

To fix this with minimal cost increase, I swap Jun to zeta (cost 8, saving 3) and Mo to alpha (cost 12, adding 8). Net change: +5.

| Worker | Task | Cost |
|--------|------|------|
| Ivo | beta | 8 |
| Jun | zeta | 8 |
| Kai | delta | 13 |
| Lea | gamma | 12 |
| Mo | alpha | 12 |
| Nia | eps | 16 |

**Verification:** Ivo→beta (position 2) and Jun→zeta (position 6) are **not adjacent** ✓

**Total cost = 69**

```json
{"unconstrained_min": 64, "assignment": {"Ivo": "beta", "Jun": "zeta", "Kai": "delta", "Lea": "gamma", "Mo": "alpha", "Nia": "eps"}, "total_cost": 69}
```