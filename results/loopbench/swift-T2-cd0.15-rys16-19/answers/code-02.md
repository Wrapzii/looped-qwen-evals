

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

    def _purge_expired(self):
        """Remove all expired entries; increment _expired for each."""
        expired_keys = [k for k, it in self._d.items() if not self._alive(it)]
        for k in expired_keys:
            del self._d[k]
            self._expired += 1

    def get(self, key, default=None):
        item = self._d.get(key)
        if item is None:
            self._misses += 1
            return default
        if not self._alive(item):
            del self._d[key]
            self._expired += 1
            self._misses += 1
            return default
        # Move to most-recently-used position
        self._d.move_to_end(key)
        self._hits += 1
        return item[0]

    def put(self, key, value, ttl=None):
        if key in self._d:
            # Update value, reset TTL, and move to MRU
            self._d[key] = (value, self._expiry(ttl))
            self._d.move_to_end(key)
            return
        # New key: purge expired entries first
        self._purge_expired()
        if len(self._d) >= self.capacity:
            # Still full: evict the least-recently-used live entry
            self._d.popitem(last=False)
            self._evictions += 1
        self._d[key] = (value, self._expiry(ttl))

    def delete(self, key):
        return self._d.pop(key, None) is not None

    def __contains__(self, key):
        item = self._d.get(key)
        return item is not None and self._alive(item)

    def __len__(self):
        return sum(1 for it in self._d.values() if self._alive(it))

    def keys(self):
        """Live keys, least- to most-recently used."""
        return [k for k, it in self._d.items() if self._alive(it)]

    def stats(self):
        return {"hits": self._hits, "misses": self._misses,
                "evictions": self._evictions, "expired": self._expired}
```