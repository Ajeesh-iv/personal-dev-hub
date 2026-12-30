"""Dynamic README.md and live SVG status badge generator for Personal Dev Hub."""

from __future__ import annotations

import html
from typing import Any

from .config import (
    GITHUB_USER,
    REPO_NAME,
    ROOT_DIR,
    TARGET_DAILY_CONTRIBUTIONS,
    ensure_dirs,
    load_json,
    now_ist,
    now_utc,
    utc_date_str,
)

SLOT_STATE_PATH = ROOT_DIR / "tracker" / "slot-state.json"
PORTFOLIO_PATH = ROOT_DIR / "tracker" / "portfolio.json"
LATEST_FEED_PATH = ROOT_DIR / "feeds" / "latest.json"
BACKLOG_PATH = ROOT_DIR / "tasks" / "backlog.json"
BADGE_SVG_PATH = ROOT_DIR / "tracker" / "status-badge.svg"


def _render_status_svg(today: str, today_slots: int, public_contribs: int, open_tasks: int, repos: int) -> None:
    effective_today = max(today_slots, public_contribs)
    pct = min(100, int((effective_today / max(1, TARGET_DAILY_CONTRIBUTIONS)) * 100))
    bar_w = int(260 * (pct / 100))
    accent = "#4ade80" if effective_today >= TARGET_DAILY_CONTRIBUTIONS else "#38bdf8"
    updated = html.escape(now_ist().strftime("%d %b %Y, %H:%M IST"))

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="840" height="170" viewBox="0 0 840 170" role="img" aria-label="Personal Dev Hub Live Status">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0b1120"/>
      <stop offset="100%" stop-color="#111827"/>
    </linearGradient>
    <linearGradient id="bar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="{accent}"/>
    </linearGradient>
  </defs>
  <rect width="840" height="170" rx="14" fill="url(#bg)" stroke="#1e293b" stroke-width="1.5"/>
  <text x="26" y="34" fill="#f8fafc" font-family="Segoe UI, Arial, sans-serif" font-size="18" font-weight="700">Personal Dev Hub — @{html.escape(GITHUB_USER)}</text>
  <text x="814" y="34" text-anchor="end" fill="#94a3b8" font-family="Consolas, monospace" font-size="12">Synced {updated}</text>

  <rect x="26" y="54" width="245" height="92" rx="10" fill="#0f172a" stroke="#1e293b"/>
  <text x="42" y="78" fill="#94a3b8" font-family="Segoe UI, Arial, sans-serif" font-size="12">TODAY'S HUB UPDATES ({html.escape(today)})</text>
  <text x="42" y="110" fill="{accent}" font-family="Consolas, monospace" font-size="24" font-weight="700">{effective_today} / {TARGET_DAILY_CONTRIBUTIONS}+</text>
  <rect x="42" y="124" width="212" height="8" rx="4" fill="#1e293b"/>
  <rect x="42" y="124" width="{min(212, int(212 * pct / 100))}" height="8" rx="4" fill="url(#bar)"/>

  <rect x="288" y="54" width="255" height="92" rx="10" fill="#0f172a" stroke="#1e293b"/>
  <text x="304" y="78" fill="#94a3b8" font-family="Segoe UI, Arial, sans-serif" font-size="12">GITHUB PORTFOLIO</text>
  <text x="304" y="110" fill="#fbbf24" font-family="Consolas, monospace" font-size="24" font-weight="700">{repos} Public Repos</text>
  <text x="304" y="132" fill="#cbd5e1" font-family="Segoe UI, Arial, sans-serif" font-size="12">Profile synced with Ajeesh-iv</text>

  <rect x="560" y="54" width="254" height="92" rx="10" fill="#0f172a" stroke="#1e293b"/>
  <text x="576" y="78" fill="#94a3b8" font-family="Segoe UI, Arial, sans-serif" font-size="12">PERSONAL TASK BOARD</text>
  <text x="576" y="110" fill="#a78bfa" font-family="Consolas, monospace" font-size="24" font-weight="700">{open_tasks} Open Tasks</text>
  <text x="576" y="132" fill="#cbd5e1" font-family="Segoe UI, Arial, sans-serif" font-size="12">CLI: python hub.py status</text>
</svg>
"""
    BADGE_SVG_PATH.write_text(svg, encoding="utf-8")


def build_readme() -> str:
    """Regenerate README.md and tracker/status-badge.svg from live workspace data."""
    ensure_dirs()
    today = utc_date_str()
    slot_state = load_json(SLOT_STATE_PATH, {"days": {}})
    today_info = slot_state.get("days", {}).get(today, {})
    completed_slots: list[str] = today_info.get("completed", [])

    portfolio = load_json(PORTFOLIO_PATH, {})
    contrib = portfolio.get("contributions", {})
    public_contribs = int(contrib.get("today_count", 0))
    public_repos = int(portfolio.get("public_repos", 0))

    feeds = load_json(LATEST_FEED_PATH, {})
    hn_items = feeds.get("hacker_news", [])[:5]
    devto_items = feeds.get("devto", [])[:5]

    backlog = load_json(BACKLOG_PATH, {"tasks": []})
    open_tasks = [t for t in backlog.get("tasks", []) if t.get("status") != "done"]

    _render_status_svg(today, len(completed_slots), public_contribs, len(open_tasks), public_repos)

    lines = [
        f"# Personal Dev Hub — @{GITHUB_USER}",
        "",
        f"Connected personal engineering workspace, knowledge vault, live tech radar, and automated daily GitHub activity engine linked to [`github.com/{GITHUB_USER}`](https://github.com/{GITHUB_USER}).",
        "",
        '<div align="center">',
        '  <img src="./tracker/status-badge.svg" width="100%" alt="Personal Dev Hub Live Status" />',
        "</div>",
        "",
        f"> **Last Synced:** `{now_ist().strftime('%Y-%m-%d %H:%M IST')}` (`{now_utc().strftime('%Y-%m-%d %H:%M UTC')}`) • **Daily Target:** `{TARGET_DAILY_CONTRIBUTIONS}+` contributions/day • **Today's Completed Sync Modules:** `{len(completed_slots)} / 12`",
        "",
        "## Quick Personal Commands",
        "",
        "```powershell",
        "# Check live status & today's contribution progress",
        "python hub.py status",
        "",
        "# Log a personal engineering note to today's journal",
        "python hub.py note \"Shipped new feature\" --tag build",
        "",
        "# Manage your personal task board",
        "python hub.py task add \"Review PRs & refactor API\"",
        "python hub.py task done 1",
        "",
        "# Add a reusable AI prompt to your vault",
        "python hub.py prompt add \"Debug FastAPI\" --category Python --body \"Trace async DB session leaks...\"",
        "",
        "# Commit & push local changes in one command",
        ".\\push.cmd \"feat: add new notes\"",
        "```",
        "",
        "## Workspace Map",
        "",
        "| Module | Purpose | Live File |",
        "| --- | --- | --- |",
        f"| 📓 **Daily Journal** | IST/UTC engineering log, deep-work checkpoints & quick notes | [`journal/{today}.md`](./journal/{today}.md) |",
        "| ✅ **Task Board** | Personal engineering priorities & completed backlog | [`tasks/TODO.md`](./tasks/TODO.md) |",
        "| 🧠 **AI Prompt Vault** | Curated & custom prompt templates for daily engineering | [`prompts/README.md`](./prompts/README.md) |",
        "| ⚡ **Snippet Library** | Reusable Python, TypeScript & PowerShell utilities | [`snippets/SPOTLIGHT.md`](./snippets/SPOTLIGHT.md) |",
        "| 🥋 **Daily Katas** | Rotating micro-patterns & architecture takeaways | [`katas/daily-kata.md`](./katas/daily-kata.md) |",
        f"| 📡 **Tech & AI Pulse** | Daily Hacker News, Dev.to & framework release digest | [`feeds/{today}.md`](./feeds/{today}.md) |",
        "| 📊 **Portfolio Tracker** | Live repo stats, contribution streak & metadata audit | [`tracker/PORTFOLIO.md`](./tracker/PORTFOLIO.md) |",
        "",
        "## Open Priorities",
        "",
    ]

    if open_tasks:
        for task in open_tasks[:6]:
            lines.append(f"- [ ] **#{task['id']}** `[{task.get('priority', 'medium').upper()}]` {task['title']}")
    else:
        lines.append("- _All current tasks completed!_")

    lines.extend(["", "## Today's AI & Engineering Pulse", ""])
    if hn_items:
        for item in hn_items:
            lines.append(f"- **HN ({item.get('score', 0)}▲):** [{item['title']}]({item['url']})")
    if devto_items:
        for item in devto_items[:3]:
            lines.append(f"- **Dev.to (❤️ {item.get('reactions', 0)}):** [{item['title']}]({item['url']})")
    if not hn_items and not devto_items:
        lines.append("- _Run `python hub.py sync` to populate today's live feed._")

    lines.extend(
        [
            "",
            "## Automated Daily Cadence (10+ Contributions/Day)",
            "",
            f"- **Cloud Scheduler:** [`.github/workflows/daily-hub-sync.yml`](./.github/workflows/daily-hub-sync.yml) runs every 2 hours (`17 */2 * * *` UTC) and performs late-day catch-up automatically so every UTC day records at least `{TARGET_DAILY_CONTRIBUTIONS}` commits under `{GITHUB_USER}`.",
            "- **Local Windows Sync:** `scripts/local_sync.ps1` keeps `d:\\git hub` pulled, synced, and backed up via Windows Task Scheduler.",
            f"- **Profile Integration:** Linked directly from [`github.com/{GITHUB_USER}`](https://github.com/{GITHUB_USER}).",
            "",
        ]
    )

    (ROOT_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8")
    return f"Rebuilt README.md and status-badge.svg ({len(completed_slots)} slots today)"
