You maintain the Python module `ttlcache.py` shown below.

## Change request

The cache misbehaves; these hidden tests currently fail:

- `get()` of an existing key must make it most-recently-used (so it is not the next eviction victim).
- `put()` of an existing key must update the value, reset its TTL and also make it most-recently-used.
- Expired entries must never be returned, must not count in `len()`, and must not cause a live entry to be evicted:
  when inserting into a full cache, expired entries are purged first; only if the cache is still full is the
  least-recently-used live entry evicted.
- `stats()` must count a lookup of an expired key as a miss (and an `expired` counter increments once per entry that
  is dropped because of expiry, however it was dropped).
- A per-entry `ttl=` passed to `put` overrides the default; `ttl=None` on the cache means "never expires".

Fix the implementation; keep the public API.

## Current `ttlcache.py`

```python
"""LRU cache with time-to-live, using an injectable clock."""
import time
from collections import OrderedDict

__all__ = ["TTLCache"]


class TTLCache:
    def __init__(self, capacity, ttl=None, clock=time.monotonic):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.ttl = ttl
        self.clock = clock
        self._d = OrderedDict()          # key -> (value, expires_at or None)
        self._hits = self._misses = self._evictions = self._expired = 0

    def _expiry(self, ttl):
        ttl = self.ttl if ttl is None else ttl
        return None if ttl is None else self.clock() + ttl

    def _alive(self, item):
        exp = item[1]
        return exp is None or self.clock() < exp

    def get(self, key, default=None):
        item = self._d.get(key)
        if item is None:
            self._misses += 1
            return default
        self._hits += 1
        return item[0]

    def put(self, key, value, ttl=None):
        if key in self._d:
            self._d[key] = (value, self._d[key][1])
            return
        if len(self._d) >= self.capacity:
            self._d.popitem(last=False)
            self._evictions += 1
        self._d[key] = (value, self._expiry(ttl))

    def delete(self, key):
        return self._d.pop(key, None) is not None

    def __contains__(self, key):
        item = self._d.get(key)
        return item is not None and self._alive(item)

    def __len__(self):
        return len(self._d)

    def keys(self):
        """Live keys, least- to most-recently used."""
        return [k for k, it in self._d.items() if self._alive(it)]

    def stats(self):
        return {"hits": self._hits, "misses": self._misses,
                "evictions": self._evictions, "expired": self._expired}
```

## What to return

Return the COMPLETE updated `ttlcache.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import ttlcache`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.