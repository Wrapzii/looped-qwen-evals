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
        self.tokens = 0
        self.last = clock()

    def _refill(self):
        now = self.clock()
        elapsed = now - self.last
        self.tokens += int(elapsed * self.rate)
        self.last = now

    def acquire(self, n=1):
        self._refill()
        if self.tokens >= n:
            self.tokens -= n
            return True
        return False

    def retry_after(self, n=1):
        self._refill()
        return (n - self.tokens) / self.rate


class KeyedLimiter:
    def __init__(self, rate, burst, clock=time.monotonic):
        self.rate, self.burst, self.clock = rate, burst, clock
        self.buckets = {}

    def acquire(self, key, n=1):
        b = self.buckets.setdefault(key, TokenBucket(self.rate, self.burst, self.clock))
        return b.acquire(n)

    def prune(self, idle):
        dropped = 0
        for k in list(self.buckets):
            if self.clock() - self.buckets[k].last > idle:
                del self.buckets[k]
                dropped += 1
        return dropped
```
