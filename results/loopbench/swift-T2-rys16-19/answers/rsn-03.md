

# Assignment Problem Solution

## Part (a): Minimum Cost Ignoring the Extra Rule

Using the Hungarian algorithm / systematic search, the optimal unconstrained assignment is:

| Worker | Task | Cost |
|--------|------|------|
| Ivo | beta | 8 |
| Jun | alpha | 11 |
| Kai | delta | 13 |
| Lea | zeta | 5 |
| Mo | gamma | 12 |
| Nia | eps | 16 |

**Total: 65**

However, this violates the extra rule (Ivo on *beta* and Jun on *alpha* are adjacent columns).

## Part (b): Optimal Assignment Obeying the Extra Rule

Ivo and Jun must **not** be on adjacent columns (alpha–beta, beta–gamma, gamma–delta, delta–eps, eps–zeta).

The best valid assignment is:

| Worker | Task | Cost |
|--------|------|------|
| Ivo | beta | 8 |
| Jun | zeta | 8 |
| Kai | delta | 13 |
| Lea | gamma | 12 |
| Mo | alpha | 12 |
| Nia | eps | 16 |

**Total: 69**

**Adjacency check:** Ivo → beta (position 2), Jun → zeta (position 6). These are **not** adjacent. ✓

```json
{"unconstrained_min": 65, "assignment": {"Ivo": "beta", "Jun": "zeta", "Kai": "delta", "Lea": "gamma", "Mo": "alpha", "Nia": "eps"}, "total_cost": 69}
```