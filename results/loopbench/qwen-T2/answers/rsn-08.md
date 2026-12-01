

Looking at the logs, I can trace the incident:

**Root cause analysis:**
- At `10:02:11.309Z`, config-agent applied bundle r1187 which changed `db.pool.max 50->5` for orders-svc.
- 33 seconds later, orders-svc reports its pool is exhausted (active=5, matching the new max).
- This leads to connection timeouts, 504s, and circuit breaker trips.
- db-primary is at 61/400 connections, 22% CPU — clearly not the bottleneck.
- Cache evictions were occurring *before* the config change and are unrelated to the orders-svc failure.

**First symptom hurting orders-svc:** The pool exhaustion warning at `10:02:44.020Z` is the first line where orders-svc itself shows the reduced pool is causing problems.

**First user-facing error:** The 504 returned by api-gw at `10:03:12.990Z`.

**Circuit breaker OPEN transitions:**
1. `10:03:31.660Z` — OPEN (error rate 38%)
2. `10:04:33.903Z` — OPEN (probe failed after HALF-OPEN)

Total: **2**

```json
{"root_cause": "B", "first_symptom": "2026-03-14T10:02:44.020Z", "first_user_error": "2026-03-14T10:03:12.990Z", "db_primary_saturated": false, "cache_related": false, "fix": "C", "breaker_opens": 2}
```