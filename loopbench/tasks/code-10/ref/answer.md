<think>Working... {"decoy": 1}</think>
Here is the file:

```python
"""Token bucket rate limiting."""
import time

__all__ = ["TokenBucket", "KeyedLimiter"]


class TokenBucket:
    def __init__(self, rate, burst, clock=time.monotonic):
        if rate <= 0 or burst <= 0:
            raise ValueError("rate and burst must be positive")
        self.rate = rate
        self.burst = burst
        self.clock = clock
        self.tokens = float(burst)
        self.last = clock()
        self.touched = self.last

    def _refill(self):
        now = self.clock()
        elapsed = max(0.0, now - self.last)
        self.tokens = min(float(self.burst), self.tokens + elapsed * self.rate)
        self.last = now

    def _check(self, n):
        if n <= 0 or n > self.burst:
            raise ValueError("bad n")

    def acquire(self, n=1):
        self._check(n)
        self._refill()
        self.touched = self.last
        if self.tokens >= n:
            self.tokens -= n
            return True
        return False

    def retry_after(self, n=1):
        self._check(n)
        self._refill()
        if self.tokens >= n:
            return 0.0
        return (n - self.tokens) / self.rate


class KeyedLimiter:
    def __init__(self, rate, burst, clock=time.monotonic):
        self.rate, self.burst, self.clock = rate, burst, clock
        self.buckets = {}

    def acquire(self, key, n=1):
        b = self.buckets.get(key)
        if b is None:
            b = self.buckets[key] = TokenBucket(self.rate, self.burst, self.clock)
        return b.acquire(n)

    def prune(self, idle):
        dropped = 0
        now = self.clock()
        for k in list(self.buckets):
            b = self.buckets[k]
            b._refill()
            if b.tokens >= b.burst and now - b.touched >= idle:
                del self.buckets[k]
                dropped += 1
        return dropped
```
