"""Live developer news, AI pulse, and framework release feed synchronizer."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .config import ROOT_DIR, ensure_dirs, fetch_json, load_json, now_ist, now_utc, save_json, utc_date_str

FEEDS_DIR = ROOT_DIR / "feeds"
LATEST_FEED_PATH = FEEDS_DIR / "latest.json"
TECH_RADAR_PATH = FEEDS_DIR / "tech-radar.json"

AI_WEB_KEYWORDS = (
    "ai", "llm", "agent", "typescript", "react", "next", "python",
    "kotlin", "postgres", "api", "github", "rag", "mcp", "prompt", "dev",
)

WATCHED_REPOS = (
    "vercel/next.js",
    "anthropics/anthropic-sdk-python",
    "openai/openai-python",
    "astral-sh/uv",
    "microsoft/TypeScript",
)


def _render_daily_feed_md(date_str: str, payload: dict[str, Any]) -> None:
    lines = [
        f"# Developer & AI Tech Pulse — {date_str}",
        "",
        f"> Last synced: `{payload.get('updated_ist', 'N/A')}` (`{payload.get('updated_utc', 'N/A')}`)",
        "",
        "## Hacker News Highlights",
        "",
    ]
    hn_items = payload.get("hacker_news", [])
    if hn_items:
        for idx, item in enumerate(hn_items, 1):
            lines.append(
                f"{idx}. [{item['title']}]({item['url']}) — `{item.get('score', 0)} pts` • by `{item.get('by', 'hn')}`"
            )
    else:
        lines.append("_No Hacker News stories synced yet._")

    lines.extend(["", "## Dev.to AI & Full-Stack Picks", ""])
    devto_items = payload.get("devto", [])
    if devto_items:
        for idx, item in enumerate(devto_items, 1):
            tags = ", ".join(f"`{t}`" for t in item.get("tags", [])[:4])
            lines.append(
                f"{idx}. [{item['title']}]({item['url']}) — ❤️ `{item.get('reactions', 0)}` {tags}"
            )
    else:
        lines.append("_No Dev.to articles synced yet._")

    lines.extend(["", "## Tracked Stack Releases", ""])
    releases = payload.get("releases", [])
    if releases:
        for rel in releases:
            lines.append(
                f"- **{rel['repo']}** → [`{rel['tag']}`]({rel['url']}) ({rel['published']})"
            )
    else:
        lines.append("_No releases synced yet._")

    lines.append("")
    (FEEDS_DIR / f"{date_str}.md").write_text("\n".join(lines), encoding="utf-8")


def sync_hacker_news(limit: int = 8) -> str:
    """Fetch top relevant Hacker News stories into feeds/latest.json and daily Markdown."""
    ensure_dirs()
    today = utc_date_str()
    payload = load_json(LATEST_FEED_PATH, {"date": today, "hacker_news": [], "devto": [], "releases": []})
    payload["date"] = today
    payload["updated_utc"] = now_utc().strftime("%Y-%m-%d %H:%M UTC")
    payload["updated_ist"] = now_ist().strftime("%Y-%m-%d %H:%M IST")

    collected: list[dict[str, Any]] = []
    fallback: list[dict[str, Any]] = []
    try:
        top_ids = fetch_json("https://hacker-news.firebaseio.com/v0/topstories.json")[:45]
        for story_id in top_ids:
            try:
                story = fetch_json(f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json", timeout=6)
            except Exception:
                continue
            if not story or story.get("type") != "story" or not story.get("title"):
                continue
            entry = {
                "id": story["id"],
                "title": story["title"].strip(),
                "url": story.get("url") or f"https://news.ycombinator.com/item?id={story['id']}",
                "score": int(story.get("score", 0)),
                "by": story.get("by", "unknown"),
            }
            title_lower = entry["title"].lower()
            if any(kw in title_lower for kw in AI_WEB_KEYWORDS):
                collected.append(entry)
            else:
                fallback.append(entry)
            if len(collected) >= limit:
                break
        if len(collected) < limit:
            collected.extend(fallback[: limit - len(collected)])
    except Exception as exc:
        payload["hn_last_note"] = f"offline-fallback: {exc}"

    if collected:
        payload["hacker_news"] = collected[:limit]
    save_json(LATEST_FEED_PATH, payload)
    _render_daily_feed_md(today, payload)
    return f"Synced {len(payload.get('hacker_news', []))} Hacker News stories"


def sync_devto(limit: int = 8) -> str:
    """Fetch top Dev.to AI and full-stack articles."""
    ensure_dirs()
    today = utc_date_str()
    payload = load_json(LATEST_FEED_PATH, {"date": today, "hacker_news": [], "devto": [], "releases": []})
    payload["date"] = today
    payload["updated_utc"] = now_utc().strftime("%Y-%m-%d %H:%M UTC")
    payload["updated_ist"] = now_ist().strftime("%Y-%m-%d %H:%M IST")

    articles: list[dict[str, Any]] = []
    seen_urls: set[str] = set()
    for url in (
        "https://dev.to/api/articles?tag=ai&top=1&per_page=8",
        "https://dev.to/api/articles?tag=typescript&top=1&per_page=6",
        "https://dev.to/api/articles?top=1&per_page=8",
    ):
        try:
            rows = fetch_json(url, timeout=10)
            for row in rows:
                link = row.get("url")
                if not link or link in seen_urls:
                    continue
                seen_urls.add(link)
                articles.append(
                    {
                        "title": (row.get("title") or "").strip(),
                        "url": link,
                        "reactions": int(row.get("positive_reactions_count", 0)),
                        "tags": row.get("tag_list") or [],
                    }
                )
                if len(articles) >= limit:
                    break
        except Exception as exc:
            payload["devto_last_note"] = f"offline-fallback: {exc}"
        if len(articles) >= limit:
            break

    if articles:
        payload["devto"] = articles[:limit]
    save_json(LATEST_FEED_PATH, payload)
    _render_daily_feed_md(today, payload)
    return f"Synced {len(payload.get('devto', []))} Dev.to articles"


def sync_tech_radar() -> str:
    """Sync latest releases from key frameworks in Ajeesh's stack."""
    ensure_dirs()
    today = utc_date_str()
    payload = load_json(LATEST_FEED_PATH, {"date": today, "hacker_news": [], "devto": [], "releases": []})
    radar = load_json(TECH_RADAR_PATH, {"updated_utc": "", "releases": []})

    releases: list[dict[str, Any]] = []
    for repo in WATCHED_REPOS:
        try:
            rel = fetch_json(f"https://api.github.com/repos/{repo}/releases/latest", timeout=8)
            releases.append(
                {
                    "repo": repo,
                    "tag": rel.get("tag_name", "latest"),
                    "name": (rel.get("name") or rel.get("tag_name") or "")[:80],
                    "url": rel.get("html_url", f"https://github.com/{repo}/releases"),
                    "published": (rel.get("published_at") or "")[:10],
                }
            )
        except Exception:
            continue

    if releases:
        radar["releases"] = releases
        payload["releases"] = releases
    radar["updated_utc"] = now_utc().strftime("%Y-%m-%d %H:%M UTC")
    radar["updated_ist"] = now_ist().strftime("%Y-%m-%d %H:%M IST")
    payload["updated_utc"] = radar["updated_utc"]
    payload["updated_ist"] = radar["updated_ist"]

    save_json(TECH_RADAR_PATH, radar)
    save_json(LATEST_FEED_PATH, payload)
    _render_daily_feed_md(today, payload)
    return f"Tracked {len(radar.get('releases', []))} stack releases"
