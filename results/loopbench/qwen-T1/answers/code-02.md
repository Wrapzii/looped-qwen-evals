

```python
"""LRU cache with time-to-live, using an injectable clock."""
import time
from collections import OrderedDict

__all__ = ["TTLCache"]

_UNSET = object()


class TTLCache:
    def __init__(self, capacity, ttl=None, clock=time.monotonic):
        if capacity <= 0:
            raise ValueError("capacity must be positive")
        self.capacity = capacity
        self.ttl = ttl
        self.clock = clock
        self._d = OrderedDict()          # key -> (value, expires_at or None)
        self._hits = self._misses = self._evictions = self._expired = 0

    def _expiry(self, ttl, now):
        if ttl is _UNSET:
            ttl = self.ttl
        return None if ttl is None else now + ttl

    def _is_live(self, item, now):
        exp = item[1]
        return exp is None or now < exp

    def _purge_expired(self, now):
        for key in list(self._d.keys()):
            if not self._is_live(self._d[key], now):
                del self._d[key]
                self._expired += 1

    def get(self, key, default=None):
        now = self.clock()
        self._purge_expired(now)

        item = self._d.get(key)
        if item is None:
            self._misses += 1
            return default

        self._hits += 1
        self._d.move_to_end(key)
        return item[0]

    def put(self, key, value, ttl=_UNSET):
        now = self.clock()
        self._purge_expired(now)

        if key in self._d:
            self._d[key] = (value, self._expiry(ttl, now))
            self._d.move_to_end(key)
            return

        if len(self._d) >= self.capacity:
            self._d.popitem(last=False)
            self._evictions += 1

        self._d[key] = (value, self._expiry(ttl, now))

    def delete(self, key):
        now = self.clock()
        self._purge_expired(now)