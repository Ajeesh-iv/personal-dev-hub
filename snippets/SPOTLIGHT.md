# Snippet Spotlight — 2026-12-31

> Selected: `python/http_retry.py` • Updated `2026-12-31 11:00 IST` (`2026-12-31 05:30 UTC`)

```py
"""Resilient HTTP JSON fetcher with exponential backoff and jitter."""

from __future__ import annotations

import json
import random
import time
import urllib.error
import urllib.request
from typing import Any


def fetch_json_with_retry(url: str, retries: int = 3, base_delay: float = 0.5) -> Any:
    """Fetch JSON from URL, retrying transient 5xx/network failures with full jitter."""
    last_err: Exception | None = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Personal-Snippet/1.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_err = exc
            if attempt == retries - 1:
                break
            sleep_for = random.uniform(0.0, min(8.0, base_delay * (2**attempt)))
            time.sleep(sleep_for)
    raise RuntimeError(f"Failed fetching {url}: {last_err}")
```
