"""Orchestrates daily personal hub modules and guarantees 10+ meaningful updates/day."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from typing import Callable

from .config import (
    AUTHOR_EMAIL,
    AUTHOR_NAME,
    ROOT_DIR,
    TARGET_DAILY_CONTRIBUTIONS,
    ensure_dirs,
    load_json,
    now_ist,
    now_utc,
    save_json,
    utc_date_str,
)
from .journal_sync import add_checkpoint, render_todo_md
from .knowledge_sync import sync_daily_kata, sync_prompt_vault, sync_snippet_spotlight
from .portfolio_sync import sync_portfolio_snapshot, sync_repo_audit
from .pulse_sync import sync_devto, sync_hacker_news, sync_tech_radar
from .readme_builder import build_readme

SLOT_STATE_PATH = ROOT_DIR / "tracker" / "slot-state.json"

SlotSpec = tuple[str, str, Callable[[], str]]

SLOTS: list[SlotSpec] = [
    ("01_morning_journal", "journal: initialize daily engineering log and morning focus", lambda: add_checkpoint("Morning Focus", "Initialized daily priorities and workspace sync")),
    ("02_portfolio_snapshot", "tracker: refresh GitHub portfolio and contribution snapshot", sync_portfolio_snapshot),
    ("03_hn_ai_pulse", "feeds: sync top AI and engineering stories from Hacker News", sync_hacker_news),
    ("04_devto_pulse", "feeds: sync curated TypeScript and AI articles from Dev.to", sync_devto),
    ("05_prompt_vault", "prompts: update AI prompt vault and daily template spotlight", sync_prompt_vault),
    ("06_midday_journal", "journal: record midday progress checkpoint and task board", lambda: f"{add_checkpoint('Midday Check', 'Reviewed task backlog and active repository builds')}; {render_todo_md()}"),
    ("07_daily_kata", "katas: publish today's engineering pattern and kata note", sync_daily_kata),
    ("08_snippet_spotlight", "snippets: index reusable utilities and spotlight snippet", sync_snippet_spotlight),
    ("09_tech_radar", "feeds: sync latest stack framework releases to tech radar", sync_tech_radar),
    ("10_repo_audit", "tracker: run public repository metadata and health audit", sync_repo_audit),
    ("11_evening_journal", "journal: log evening wrap-up and daily contribution summary", lambda: add_checkpoint("Evening Wrap-Up", "Consolidated today's notes, feeds, and GitHub stats")),
    ("12_dashboard_render", "docs: rebuild live README command center and status SVG", build_readme),
]

SLOT_MAP = {name: (msg, fn) for name, msg, fn in SLOTS}


def _run_git(*args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    import time

    last_err: subprocess.CalledProcessError | None = None
    for attempt in range(3):
        try:
            return subprocess.run(
                ["git", *args],
                cwd=str(ROOT_DIR),
                text=True,
                capture_output=True,
                check=check,
            )
        except subprocess.CalledProcessError as exc:
            last_err = exc
            if exc.returncode == 128 and attempt < 2:
                time.sleep(0.5)
                continue
            detail = (exc.stderr or exc.stdout or "").strip()
            raise RuntimeError(f"git {' '.join(args)} failed ({exc.returncode}): {detail}") from exc
    raise RuntimeError(f"git {' '.join(args)} failed: {last_err}")


def _today_git_commit_count(today_utc: str) -> int:
    try:
        res = _run_git(
            "log",
            f"--since={today_utc}T00:00:00Z",
            f"--author={AUTHOR_EMAIL}",
            "--oneline",
            check=False,
        )
        if res.returncode != 0:
            return 0
        return len([line for line in res.stdout.splitlines() if line.strip()])
    except Exception:
        return 0


def _ensure_git_identity() -> None:
    _run_git("config", "user.name", AUTHOR_NAME, check=False)
    _run_git("config", "user.email", AUTHOR_EMAIL, check=False)


def _commit_slot(slot_name: str, commit_msg: str) -> bool:
    _ensure_git_identity()
    _run_git("add", "-A")
    status = _run_git("status", "--porcelain")
    if not status.stdout.strip():
        return False
    _run_git("commit", "-m", f"{commit_msg} [{slot_name}]")
    return True


def run_slot(slot_name: str, do_commit: bool = False) -> str:
    """Execute one named sync slot, update slot-state.json, and optionally commit."""
    ensure_dirs()
    if slot_name not in SLOT_MAP:
        raise ValueError(f"Unknown slot '{slot_name}'. Valid: {', '.join(SLOT_MAP)}")

    commit_msg, handler = SLOT_MAP[slot_name]
    summary = handler()

    today = utc_date_str()
    state = load_json(SLOT_STATE_PATH, {"days": {}})
    days = state.setdefault("days", {})
    # Keep state file compact: retain last 30 days.
    if len(days) > 30:
        for old_key in sorted(days.keys())[:-30]:
            days.pop(old_key, None)

    day_entry = days.setdefault(today, {"completed": [], "runs": []})
    if slot_name not in day_entry["completed"]:
        day_entry["completed"].append(slot_name)
    day_entry["runs"].append(
        {
            "slot": slot_name,
            "summary": summary,
            "utc": now_utc().strftime("%Y-%m-%d %H:%M:%S UTC"),
            "ist": now_ist().strftime("%Y-%m-%d %H:%M:%S IST"),
        }
    )
    save_json(SLOT_STATE_PATH, state)

    # Keep README badge aligned after dashboard-visible updates without looping on the final dashboard slot.
    if slot_name != SLOTS[-1][0] and (ROOT_DIR / "README.md").exists():
        build_readme()

    committed = _commit_slot(slot_name, commit_msg) if do_commit else False
    return f"[{slot_name}] {summary}" + (" (committed)" if committed else "")


def run_orchestrator(mode: str, slot: str | None, do_commit: bool, target: int) -> list[str]:
    """Run scheduled, catchup, or single-slot updates."""
    ensure_dirs()
    today = utc_date_str()
    state = load_json(SLOT_STATE_PATH, {"days": {}})
    completed_today: list[str] = list(state.get("days", {}).get(today, {}).get("completed", []))
    pending = [name for name, _, _ in SLOTS if name not in completed_today]

    results: list[str] = []
    if mode == "slot":
        chosen = slot or (pending[0] if pending else SLOTS[-1][0])
        results.append(run_slot(chosen, do_commit=do_commit))
        return results

    commits_today = _today_git_commit_count(today)
    hour_utc = now_utc().hour

    if mode == "scheduled":
        # Always execute at least the next due slot.
        if pending:
            results.append(run_slot(pending.pop(0), do_commit=do_commit))
        else:
            # All 12 slots done today: refresh live feed + README if extra scheduled tick fires.
            results.append(run_slot(SLOTS[2][0], do_commit=do_commit))
            results.append(run_slot(SLOTS[-1][0], do_commit=do_commit))

        # Late-day guarantee: starting at 16:00 UTC (21:30 IST), catch up any missed earlier slots
        # so every UTC & IST day reliably reaches >= target contributions even if earlier crons skipped.
        if hour_utc >= 16:
            commits_today = _today_git_commit_count(today) if do_commit else len(
                load_json(SLOT_STATE_PATH, {"days": {}}).get("days", {}).get(today, {}).get("completed", [])
            )
            while commits_today < target and pending:
                results.append(run_slot(pending.pop(0), do_commit=do_commit))
                commits_today = _today_git_commit_count(today) if do_commit else commits_today + 1
        return results

    if mode == "catchup":
        last_slot = SLOTS[-1][0]
        if not pending and commits_today >= target:
            results.append(run_slot(last_slot, do_commit=do_commit))
            return results
        current_count = commits_today if do_commit else len(completed_today)
        while current_count < target and pending:
            results.append(run_slot(pending.pop(0), do_commit=do_commit))
            current_count = _today_git_commit_count(today) if do_commit else current_count + 1
        # Keep dashboard/README updated at the end if the final slot hasn't run yet today.
        if last_slot in pending:
            results.append(run_slot(last_slot, do_commit=do_commit))
        return results

    raise ValueError(f"Unsupported mode: {mode}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Daily Personal Dev Hub orchestrator")
    parser.add_argument("--mode", choices=("scheduled", "catchup", "slot"), default="scheduled")
    parser.add_argument("--slot", help="Specific slot name when --mode=slot")
    parser.add_argument("--target", type=int, default=TARGET_DAILY_CONTRIBUTIONS)
    parser.add_argument("--commit", action="store_true", help="Create a git commit per completed slot")
    args = parser.parse_args(argv)

    outputs = run_orchestrator(args.mode, args.slot, args.commit, args.target)
    for line in outputs:
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
