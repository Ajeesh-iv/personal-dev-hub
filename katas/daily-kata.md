# Daily Engineering Kata — 2026-12-31

> Refreshed: `2026-12-31 11:00 IST` (`2026-12-31 05:30 UTC`)

## Web Performance — Exponential Backoff with Full Jitter

**Key Principle:** Always combine retry backoff with random jitter to prevent synchronized thundering-herd retries against APIs.

```
delay = random.uniform(0, min(cap_s, base_s * (2 ** attempt)))
```
