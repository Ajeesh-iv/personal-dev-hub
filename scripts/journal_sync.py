"""Personal engineering journal and task backlog management."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .config import ROOT_DIR, ensure_dirs, load_json, now_ist, now_utc, save_json, utc_date_str

JOURNAL_DIR = ROOT_DIR / "journal"
TASKS_DIR = ROOT_DIR / "tasks"
BACKLOG_JSON = TASKS_DIR / "backlog.json"
TODO_MD = TASKS_DIR / "TODO.md"

DEFAULT_BACKLOG: dict[str, Any] = {
    "next_id": 4,
    "tasks": [
        {
            "id": 1,
            "title": "Maintain 10+ daily engineering updates & commits",
            "priority": "high",
            "status": "open",
            "created": "2026-12-30",
        },
        {
            "id": 2,
            "title": "Add clear descriptions to older public GitHub repositories",
            "priority": "medium",
            "status": "open",
            "created": "2026-12-30",
        },
        {
            "id": 3,
            "title": "Document reusable AI prompt & TypeScript patterns in Personal Dev Hub",
            "priority": "medium",
            "status": "open",
            "created": "2026-12-30",
        },
    ],
}


def render_todo_md(backlog: dict[str, Any] | None = None) -> str:
    """Render tasks/TODO.md from tasks/backlog.json."""
    ensure_dirs()
    TASKS_DIR.mkdir(parents=True, exist_ok=True)
    data = backlog if backlog is not None else load_json(BACKLOG_JSON, DEFAULT_BACKLOG)
    if not BACKLOG_JSON.exists():
        save_json(BACKLOG_JSON, data)

    open_tasks = [t for t in data.get("tasks", []) if t.get("status") != "done"]
    done_tasks = [t for t in data.get("tasks", []) if t.get("status") == "done"]

    lines = [
        "# Personal Engineering Task Board",
        "",
        f"> Last synced: `{now_ist().strftime('%Y-%m-%d %H:%M IST')}` (`{now_utc().strftime('%Y-%m-%d %H:%M UTC')}`)",
        "",
        f"## Open Priorities ({len(open_tasks)})",
        "",
    ]
    if open_tasks:
        for task in open_tasks:
            lines.append(
                f"- [ ] **#{task['id']}** `[{task.get('priority', 'medium').upper()}]` {task['title']} *(added {task.get('created', '')})*"
            )
    else:
        lines.append("_All caught up! Add a task with `python hub.py task add \"...\"`._")

    lines.extend(["", f"## Completed ({len(done_tasks)})", ""])
    for task in done_tasks[-15:]:
        lines.append(f"- [x] **#{task['id']}** {task['title']} *(done {task.get('completed', '')})*")
    lines.append("")

    TODO_MD.write_text("\n".join(lines), encoding="utf-8")
    return f"Rendered TODO.md ({len(open_tasks)} open, {len(done_tasks)} done)"


def add_task(title: str, priority: str = "medium") -> dict[str, Any]:
    """Add a new task to the personal backlog."""
    ensure_dirs()
    TASKS_DIR.mkdir(parents=True, exist_ok=True)
    data = load_json(BACKLOG_JSON, DEFAULT_BACKLOG)
    task_id = int(data.get("next_id", len(data.get("tasks", [])) + 1))
    task = {
        "id": task_id,
        "title": title.strip(),
        "priority": priority.lower(),
        "status": "open",
        "created": utc_date_str(),
    }
    data.setdefault("tasks", []).append(task)
    data["next_id"] = task_id + 1
    save_json(BACKLOG_JSON, data)
    render_todo_md(data)
    return task


def complete_task(task_id: int) -> bool:
    """Mark a task ID as done."""
    ensure_dirs()
    TASKS_DIR.mkdir(parents=True, exist_ok=True)
    data = load_json(BACKLOG_JSON, DEFAULT_BACKLOG)
    for task in data.get("tasks", []):
        if int(task["id"]) == task_id:
            task["status"] = "done"
            task["completed"] = utc_date_str()
            save_json(BACKLOG_JSON, data)
            render_todo_md(data)
            return True
    return False


def ensure_daily_journal(date_str: str | None = None) -> Path:
    """Create today's journal Markdown file if it does not yet exist."""
    ensure_dirs()
    JOURNAL_DIR.mkdir(parents=True, exist_ok=True)
    day = date_str or utc_date_str()
    path = JOURNAL_DIR / f"{day}.md"
    if not path.exists():
        content = "\n".join(
            [
                f"# Engineering Log — {day}",
                "",
                "## Focus & Priorities",
                "- Ship meaningful code & improvements across personal projects",
                "- Track daily AI/Web Dev findings and keep GitHub activity consistent",
                "",
                "## Engineering Checkpoints",
                "",
                "## Notes & Learnings",
                "- Use `python hub.py note \"your quick note\"` to append insights anytime.",
                "",
            ]
        )
        path.write_text(content, encoding="utf-8")
    return path


def add_checkpoint(phase: str, summary: str, date_str: str | None = None) -> str:
    """Append or update a structured engineering checkpoint in today's journal."""
    path = ensure_daily_journal(date_str)
    text = path.read_text(encoding="utf-8")
    ist_stamp = now_ist().strftime("%H:%M IST")
    utc_stamp = now_utc().strftime("%H:%M UTC")
    bullet = f"- **[{phase}]** `{ist_stamp}` (`{utc_stamp}`) — {summary}"

    marker = "## Notes & Learnings"
    if f"**[{phase}]**" in text:
        lines = [bullet if f"**[{phase}]**" in line else line for line in text.splitlines()]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    elif marker in text:
        updated = text.replace(marker, f"{bullet}\n\n{marker}", 1)
        path.write_text(updated, encoding="utf-8")
    else:
        path.write_text(text.rstrip() + f"\n{bullet}\n", encoding="utf-8")
    return f"Logged {phase} checkpoint in journal/{path.name}"


def add_note(note_text: str, tag: str = "dev") -> Path:
    """Append a user note under Notes & Learnings in today's journal."""
    path = ensure_daily_journal()
    ist_stamp = now_ist().strftime("%H:%M IST")
    entry = f"- `{ist_stamp}` `#{tag}` {note_text.strip()}"
    text = path.read_text(encoding="utf-8").rstrip()
    path.write_text(f"{text}\n{entry}\n", encoding="utf-8")
    return path
