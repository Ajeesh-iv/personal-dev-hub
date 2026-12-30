"""Shared configuration, date helpers, and safe HTTP/JSON utilities."""

from __future__ import annotations

import datetime as dt
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
GITHUB_USER = "Ajeesh-iv"
REPO_NAME = "personal-dev-hub"
AUTHOR_NAME = "Ajeesh-iv"
AUTHOR_EMAIL = "perfectjeenie@gmail.com"
TARGET_DAILY_CONTRIBUTIONS = 10

IST = dt.timezone(dt.timedelta(hours=5, minutes=30), name="IST")

DATA_DIRS = (
    ROOT_DIR / "journal",
    ROOT_DIR / "tasks",
    ROOT_DIR / "prompts",
    ROOT_DIR / "snippets" / "python",
    ROOT_DIR / "snippets" / "typescript",
    ROOT_DIR / "snippets" / "powershell",
    ROOT_DIR / "feeds",
    ROOT_DIR / "tracker",
    ROOT_DIR / "katas",
)


def ensure_dirs() -> None:
    """Create required workspace directories if they do not exist."""
    for directory in DATA_DIRS:
        directory.mkdir(parents=True, exist_ok=True)


def now_utc() -> dt.datetime:
    """Return current UTC datetime."""
    return dt.datetime.now(dt.timezone.utc)


def now_ist() -> dt.datetime:
    """Return current Asia/Kolkata (IST) datetime."""
    return now_utc().astimezone(IST)


def utc_date_str(when: dt.datetime | None = None) -> str:
    """Format a datetime as YYYY-MM-DD in UTC."""
    target = (when or now_utc()).astimezone(dt.timezone.utc)
    return target.strftime("%Y-%m-%d")


def ist_date_str(when: dt.datetime | None = None) -> str:
    """Format a datetime as YYYY-MM-DD in IST."""
    target = (when or now_utc()).astimezone(IST)
    return target.strftime("%Y-%m-%d")


def load_json(path: Path, default: Any) -> Any:
    """Read JSON from disk, returning a copy-like default if missing or corrupt."""
    if not path.exists():
        return json.loads(json.dumps(default))
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return json.loads(json.dumps(default))


def save_json(path: Path, payload: Any) -> None:
    """Write formatted JSON atomically enough for repo tracking."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def fetch_text(url: str, headers: dict[str, str] | None = None, timeout: int = 12) -> str:
    """Fetch URL content as UTF-8 text."""
    req_headers = {"User-Agent": "Ajeesh-Personal-Dev-Hub/1.0"}
    if headers:
        req_headers.update(headers)
    if "api.github.com" in url:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if token:
            req_headers["Authorization"] = f"Bearer {token}"
        req_headers.setdefault("Accept", "application/vnd.github+json")
    request = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8", errors="replace")


def fetch_json(url: str, headers: dict[str, str] | None = None, timeout: int = 12) -> Any:
    """Fetch and parse JSON from a URL."""
    return json.loads(fetch_text(url, headers=headers, timeout=timeout))
