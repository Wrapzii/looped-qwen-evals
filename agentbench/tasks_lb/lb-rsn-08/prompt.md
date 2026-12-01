Here is an excerpt of aggregated production logs around an incident:

```text
2026-03-14T10:00:02.114Z cache-svc   WARN  eviction rate high: 412 keys/s (threshold 400)
2026-03-14T10:00:05.870Z api-gw      INFO  p99=212ms rps=1840
2026-03-14T10:00:31.002Z auth-svc    WARN  TLS certificate for auth.internal expires in 29 days
2026-03-14T10:01:05.871Z api-gw      INFO  p99=219ms rps=1856
2026-03-14T10:01:40.554Z cache-svc   WARN  eviction rate high: 431 keys/s (threshold 400)
2026-03-14T10:02:11.309Z config-agent INFO  applied bundle r1187 to orders-svc (changed: db.pool.max 50->5, http.timeout 30s->30s, log.level info->info)
2026-03-14T10:02:11.950Z orders-svc  INFO  hot-reload complete, bundle r1187
2026-03-14T10:02:44.020Z orders-svc  WARN  db pool exhausted, waiting for connection (active=5 idle=0 waiters=3)
2026-03-14T10:02:49.300Z inventory-svc GC   pause 1.8s (old gen 91%)
2026-03-14T10:03:05.873Z api-gw      INFO  p99=611ms rps=1849
2026-03-14T10:03:12.145Z orders-svc  ERROR acquire connection timed out after 2000ms (waiters=41)
2026-03-14T10:03:12.990Z api-gw      WARN  upstream orders-svc 504 on POST /v1/orders (2031ms)
2026-03-14T10:03:13.402Z auth-svc    WARN  token introspection slow: 380ms
2026-03-14T10:03:20.118Z orders-svc  ERROR acquire connection timed out after 2000ms (waiters=77)
2026-03-14T10:03:31.660Z api-gw      ERROR circuit breaker OPEN for orders-svc (error rate 38%)
2026-03-14T10:03:32.004Z inventory-svc WARN reservation callback from orders-svc missing for 12 orders
2026-03-14T10:03:40.551Z cache-svc   WARN  eviction rate high: 428 keys/s (threshold 400)
2026-03-14T10:03:58.230Z db-primary  INFO  connections: 61/400 in use, cpu 22%
2026-03-14T10:04:05.874Z api-gw      INFO  p99=2410ms rps=1210
2026-03-14T10:04:31.661Z api-gw      INFO  circuit breaker HALF-OPEN for orders-svc
2026-03-14T10:04:33.902Z orders-svc  ERROR acquire connection timed out after 2000ms (waiters=19)
2026-03-14T10:04:33.903Z api-gw      ERROR circuit breaker OPEN for orders-svc (probe failed)
2026-03-14T10:05:02.007Z inventory-svc GC   pause 0.4s (old gen 64%)
2026-03-14T10:05:05.875Z api-gw      INFO  p99=2380ms rps=1190
```

Answer:
1. `root_cause`: A) cache-svc evictions overloading the database  B) the configuration bundle r1187 shrinking the orders-svc DB connection pool  C) inventory-svc GC pauses delaying order reservations  D) db-primary running out of connections  E) the expiring auth certificate
2. `first_symptom`: timestamp (exactly as printed) of the first log line that shows the root cause starting to hurt orders-svc itself
3. `first_user_error`: timestamp of the first line showing a failed client request
4. `db_primary_saturated`: true/false - does the log show the database server itself was saturated?
5. `cache_related`: true/false - is the cache eviction warning part of this incident's causal chain?
6. `fix`: A) restart inventory-svc  B) raise db-primary max_connections  C) roll back/correct db.pool.max for orders-svc D) increase api-gw circuit breaker threshold  E) flush cache-svc
7. `breaker_opens`: how many times did the circuit breaker transition to OPEN in this excerpt?

When you are done, end your reply with your final answer as a single JSON object in a ```json fenced block, using exactly these keys:
```json
{"root_cause": "<letter>", "first_symptom": "<timestamp>", "first_user_error": "<timestamp>", "db_primary_saturated": <bool>, "cache_related": <bool>, "fix": "<letter>", "breaker_opens": <int>}
```


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.