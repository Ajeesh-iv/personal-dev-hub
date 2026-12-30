"""Personal GitHub portfolio snapshot, contribution tracking, and repo health audit."""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Any

from .config import (
    GITHUB_USER,
    ROOT_DIR,
    TARGET_DAILY_CONTRIBUTIONS,
    ensure_dirs,
    fetch_json,
    fetch_text,
    load_json,
    now_ist,
    now_utc,
    save_json,
    utc_date_str,
)

TRACKER_DIR = ROOT_DIR / "tracker"
PORTFOLIO_JSON = TRACKER_DIR / "portfolio.json"
PORTFOLIO_MD = TRACKER_DIR / "PORTFOLIO.md"
METRICS_CSV = TRACKER_DIR / "daily-metrics.csv"
AUDIT_MD = TRACKER_DIR / "REPO_AUDIT.md"


def _fetch_contribution_summary(username: str) -> dict[str, Any]:
    """Fetch public contribution calendar totals and today's count."""
    today = utc_date_str()
    result = {"total_year": 0, "today_count": 0, "active_days": 0, "current_streak": 0}
    try:
        html_doc = fetch_text(f"https://github.com/users/{username}/contributions", timeout=12)
        tip_counts: dict[str, int] = {}
        for tid, tip in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]+)</tool-tip>', html_doc):
            match = re.match(r"(\d+)\s+contribution", tip.strip())
            tip_counts[tid] = int(match.group(1)) if match else 0

        days: list[tuple[str, int]] = []
        for td in re.findall(r'<td[^>]*class="ContributionCalendar-day"[^>]*>', html_doc):
            dm = re.search(r'data-date="([^"]+)"', td)
            im = re.search(r'id="([^"]+)"', td)
            if dm and im:
                days.append((dm.group(1), tip_counts.get(im.group(1), 0)))
        if days:
            days.sort(key=lambda pair: pair[0])
            result["total_year"] = sum(c for _, c in days)
            result["active_days"] = sum(1 for _, c in days if c > 0)
            for d_str, cnt in days:
                if d_str == today:
                    result["today_count"] = cnt
            streak = 0
            last_date = days[-1][0]
            for d_str, cnt in reversed(days):
                if cnt > 0:
                    streak += 1
                elif d_str == last_date:
                    continue
                else:
                    break
            result["current_streak"] = streak
    except Exception:
        pass
    return result


def _upsert_daily_metrics(today: str, payload: dict[str, Any]) -> None:
    """Update today's metrics row in tracker/daily-metrics.csv."""
    headers = [
        "date_utc",
        "public_repos",
        "total_stars",
        "followers",
        "year_contributions",
        "today_contributions",
        "current_streak",
        "updated_utc",
    ]
    rows: dict[str, dict[str, str]] = {}
    if METRICS_CSV.exists():
        with METRICS_CSV.open("r", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                if row.get("date_utc"):
                    rows[row["date_utc"]] = row

    contrib = payload.get("contributions", {})
    rows[today] = {
        "date_utc": today,
        "public_repos": str(payload.get("public_repos", 0)),
        "total_stars": str(payload.get("total_stars", 0)),
        "followers": str(payload.get("followers", 0)),
        "year_contributions": str(contrib.get("total_year", 0)),
        "today_contributions": str(contrib.get("today_count", 0)),
        "current_streak": str(contrib.get("current_streak", 0)),
        "updated_utc": payload.get("updated_utc", ""),
    }

    with METRICS_CSV.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=headers)
        writer.writeheader()
        for date_key in sorted(rows.keys()):
            writer.writerow(rows[date_key])


def sync_portfolio_snapshot() -> str:
    """Refresh GitHub user profile, public repositories, and contribution stats."""
    ensure_dirs()
    today = utc_date_str()
    existing = load_json(PORTFOLIO_JSON, {})
    snapshot: dict[str, Any] = {
        "username": GITHUB_USER,
        "updated_utc": now_utc().strftime("%Y-%m-%d %H:%M UTC"),
        "updated_ist": now_ist().strftime("%Y-%m-%d %H:%M IST"),
        "public_repos": existing.get("public_repos", 0),
        "followers": existing.get("followers", 0),
        "total_stars": existing.get("total_stars", 0),
        "contributions": existing.get("contributions", {}),
        "repos": existing.get("repos", []),
    }

    try:
        user = fetch_json(f"https://api.github.com/users/{GITHUB_USER}", timeout=12)
        repos = fetch_json(f"https://api.github.com/users/{GITHUB_USER}/repos?per_page=100&sort=pushed", timeout=12)
        snapshot["public_repos"] = int(user.get("public_repos", len(repos)))
        snapshot["followers"] = int(user.get("followers", 0))
        snapshot["total_stars"] = sum(int(r.get("stargazers_count", 0)) for r in repos)
        snapshot["repos"] = [
            {
                "name": r.get("name", ""),
                "url": r.get("html_url", ""),
                "language": r.get("language") or "Markdown",
                "stars": int(r.get("stargazers_count", 0)),
                "open_issues": int(r.get("open_issues_count", 0)),
                "pushed_at": (r.get("pushed_at") or "")[:10],
                "description": (r.get("description") or "").strip(),
            }
            for r in repos
        ]
    except Exception as exc:
        snapshot["api_note"] = f"cached-fallback: {exc}"

    contrib = _fetch_contribution_summary(GITHUB_USER)
    if contrib.get("total_year", 0) > 0 or not snapshot["contributions"]:
        snapshot["contributions"] = contrib

    save_json(PORTFOLIO_JSON, snapshot)
    _upsert_daily_metrics(today, snapshot)

    lines = [
        f"# GitHub Portfolio Snapshot — @{GITHUB_USER}",
        "",
        f"> Updated: `{snapshot['updated_ist']}` (`{snapshot['updated_utc']}`)",
        "",
        f"- **Public Repos:** `{snapshot['public_repos']}`",
        f"- **Total Stars:** `{snapshot['total_stars']}`",
        f"- **Followers:** `{snapshot['followers']}`",
        f"- **Yearly Contributions:** `{snapshot['contributions'].get('total_year', 0)}`",
        f"- **Today's Public Contributions:** `{snapshot['contributions'].get('today_count', 0)}` / `{TARGET_DAILY_CONTRIBUTIONS}+ target`",
        f"- **Current Streak:** `{snapshot['contributions'].get('current_streak', 0)} days`",
        "",
        "| Repository | Stack | Stars | Last Pushed | Description |",
        "| --- | --- | ---: | --- | --- |",
    ]
    for repo in snapshot["repos"][:20]:
        desc = repo["description"].replace("|", "/") or "—"
        lines.append(
            f"| [{repo['name']}]({repo['url']}) | `{repo['language']}` | {repo['stars']} | `{repo['pushed_at']}` | {desc} |"
        )
    lines.append("")
    PORTFOLIO_MD.write_text("\n".join(lines), encoding="utf-8")
    return f"Portfolio synced ({snapshot['public_repos']} repos, {snapshot['contributions'].get('today_count', 0)} today contribs)"


def sync_repo_audit() -> str:
    """Audit public repository metadata quality and generate cleanup recommendations."""
    ensure_dirs()
    snapshot = load_json(PORTFOLIO_JSON, {"repos": []})
    repos = snapshot.get("repos", [])
    missing_desc = [r["name"] for r in repos if not r.get("description") or r.get("description") == "nothing"]
    stale_repos = [r["name"] for r in repos if r.get("pushed_at", "") < "2026-10-01"]
    active_repos = [r["name"] for r in repos if r.get("pushed_at", "") >= "2026-12-01"]

    lines = [
        f"# Repository Health Audit — @{GITHUB_USER}",
        "",
        f"> Generated: `{now_ist().strftime('%Y-%m-%d %H:%M IST')}` (`{now_utc().strftime('%Y-%m-%d %H:%M UTC')}`)",
        "",
        f"- **Total Audited Public Repos:** `{len(repos)}`",
        f"- **Active This Month (Dec 2026+):** `{len(active_repos)}`",
        f"- **Missing / Placeholder Descriptions:** `{len(missing_desc)}`",
        f"- **Needs Fresh README / Update Check:** `{len(stale_repos)}`",
        "",
        "## Repos Needing Better Descriptions",
        "",
    ]
    if missing_desc:
        for name in missing_desc:
            lines.append(f"- `{name}` — add a clear recruiter-friendly 1-line summary")
    else:
        lines.append("- All public repositories have descriptions!")

    lines.extend(["", "## Recently Active Repositories", ""])
    for name in active_repos[:10]:
        lines.append(f"- `{name}`")
    lines.append("")
    AUDIT_MD.write_text("\n".join(lines), encoding="utf-8")
    return f"Audited {len(repos)} repos ({len(missing_desc)} need descriptions)"
