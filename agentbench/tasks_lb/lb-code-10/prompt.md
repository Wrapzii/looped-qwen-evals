You maintain the Python module `ratelimit.py` shown below.

## Change request

The rate limiter has several bugs (hidden tests use a fake clock):

- Refill must be continuous: tokens accrue at `rate` tokens per second as a float, never lost to rounding, and never
  exceed `burst`.
- `acquire(n)` either takes `n` tokens and returns True, or takes nothing and returns False. `n` larger than `burst`
  raises ValueError; `n <= 0` raises ValueError.
- `retry_after(n)` returns the number of seconds until `n` tokens will be available (0.0 if available now), without
  consuming anything.
- If the clock goes backwards, treat elapsed time as 0 (do not remove tokens), and continue from the new time.
- A new limiter starts full.
- `KeyedLimiter` keeps an independent bucket per key, created lazily with the same rate/burst, and `prune(idle)` drops
  buckets that are full and have not been touched for at least `idle` seconds, returning how many were dropped.

## Current `ratelimit.py`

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

## What to return

Return the COMPLETE updated `ratelimit.py` in a single ```python fenced block (a unified diff against the file above
in a ```diff block is also accepted). Standard library only. Hidden tests will `import ratelimit`; keep the public
names. Do not include tests in the file.


---
You are working in a Linux sandbox (no network). `python3`, `gcc`, `objdump` and the usual shell tools are
available in /workspace: use them to explore, test and verify your work as much as you find useful.

When you are done, write your complete final answer, in exactly the format the task above asks for (including any
code blocks and the JSON block), to `/workspace/ANSWER.md`. That file is what gets graded.