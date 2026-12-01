

Looking at the log timeline, I can trace the incident:

**Root Cause Analysis:**
- At `10:02:11.309Z`, config-agent applied bundle r1187 which changed `db.pool.max 50->5` for orders-svc.
- Immediately after hot-reload, orders-svc began exhausting its (now tiny) 5-connection pool.
- db-primary itself was only at 61/400 connections with 22% CPU — not saturated.
- Cache evictions were a pre-existing background condition (present before and after the incident) and not causally linked.

**Key timestamps:**
- First symptom hitting orders-svc: `10:02:44.020Z` (db pool exhausted, active=5)
- First user-facing error: `10:03:12.990Z` (api-gw 504 on POST /v1/orders)
- Circuit breaker went OPEN twice: `10:03:31.660Z` and `10:04:33.903Z`

```json
{"root_cause": "B", "first_symptom": "2026-03-14T10:02:44.020Z", "first_user_error": "2026-03-14T10:03:12.990Z", "db_primary_saturated": false, "cache_related": false, "fix": "C", "breaker_opens": 2}
```