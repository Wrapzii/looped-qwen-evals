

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

    def _refill(self):
        now = self.clock()
        elapsed = now - self.last
        if elapsed > 0:
            self.tokens = min(self.burst, self.tokens + elapsed * self.rate)
        self.last = now

    def acquire(self, n=1):
        if n <= 0:
            raise ValueError("n must be positive")
        if n > self.burst:
            raise ValueError("n cannot exceed burst")
        self._refill()
        if self.tokens >= n:
            self.tokens -= n
            return True
        return False

    def retry_after(self, n=1):
        if n <= 0:
            raise ValueError("n must be positive")
        if n > self.burst:
            raise ValueError("n cannot exceed burst")
        self._refill()
        if self.tokens >= n:
            return 0.0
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
        now = self.clock()
        for k in list(self.buckets):
            b = self.buckets[k]
            old_last = b.last
            b._refill()
            if b.tokens >= b.burst and now - old_last >= idle:
                del self.buckets[k]
                dropped += 1
        return dropped
```