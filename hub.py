#!/usr/bin/env python3
"""Personal Dev Hub CLI — manage notes, tasks, prompts, feeds, and GitHub sync."""

from __future__ import annotations

import argparse
import subprocess
import sys

from scripts.config import ROOT_DIR, TARGET_DAILY_CONTRIBUTIONS, ensure_dirs, load_json, now_ist, utc_date_str
from scripts.daily_orchestrator import SLOTS, run_orchestrator, run_slot
from scripts.journal_sync import BACKLOG_JSON, add_note, add_task, complete_task, render_todo_md
from scripts.knowledge_sync import add_prompt
from scripts.readme_builder import SLOT_STATE_PATH, build_readme


def _cmd_status() -> int:
    ensure_dirs()
    today = utc_date_str()
    slot_state = load_json(SLOT_STATE_PATH, {"days": {}})
    completed = slot_state.get("days", {}).get(today, {}).get("completed", [])
    backlog = load_json(BACKLOG_JSON, {"tasks": []})
    open_tasks = [t for t in backlog.get("tasks", []) if t.get("status") != "done"]

    res = subprocess.run(
        ["git", "log", f"--since={today}T00:00:00Z", "--oneline"],
        cwd=str(ROOT_DIR),
        text=True,
        capture_output=True,
        check=False,
    )
    local_commits = len([l for l in res.stdout.splitlines() if l.strip()]) if res.returncode == 0 else 0

    print(f"Personal Dev Hub Status ({now_ist().strftime('%Y-%m-%d %H:%M IST')})")
    print(f"- Today UTC: {today}")
    print(f"- Local commits today: {local_commits} / {TARGET_DAILY_CONTRIBUTIONS}+ target")
    print(f"- Completed sync slots today: {len(completed)} / {len(SLOTS)}")
    print(f"- Open tasks: {len(open_tasks)}")
    for task in open_tasks[:5]:
        print(f"  #{task['id']} [{task.get('priority', 'medium')}] {task['title']}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="hub.py", description="Personal Dev Hub CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="Show today's contribution progress and tasks")

    note_p = sub.add_parser("note", help="Append a quick note to today's engineering journal")
    note_p.add_argument("text", help="Note text")
    note_p.add_argument("--tag", default="dev", help="Optional tag")

    task_p = sub.add_parser("task", help="Manage personal engineering tasks")
    task_sub = task_p.add_subparsers(dest="task_action", required=True)
    task_sub.add_parser("list", help="List tasks")
    t_add = task_sub.add_parser("add", help="Add a task")
    t_add.add_argument("title")
    t_add.add_argument("--priority", choices=("high", "medium", "low"), default="medium")
    t_done = task_sub.add_parser("done", help="Mark a task completed")
    t_done.add_argument("id", type=int)

    prompt_p = sub.add_parser("prompt", help="Add a prompt to your personal vault")
    prompt_sub = prompt_p.add_subparsers(dest="prompt_action", required=True)
    p_add = prompt_sub.add_parser("add", help="Add a new prompt")
    p_add.add_argument("title")
    p_add.add_argument("--category", default="General")
    p_add.add_argument("--body", required=True)

    sync_p = sub.add_parser("sync", help="Run hub sync slots")
    sync_p.add_argument("--mode", choices=("scheduled", "catchup", "slot"), default="slot")
    sync_p.add_argument("--slot", help="Specific slot name")
    sync_p.add_argument("--commit", action="store_true", help="Commit changes after running")

    args = parser.parse_args(argv)

    if args.command == "status":
        return _cmd_status()

    if args.command == "note":
        path = add_note(args.text, tag=args.tag)
        build_readme()
        print(f"Added note to {path.relative_to(ROOT_DIR)}")
        return 0

    if args.command == "task":
        if args.task_action == "list":
            backlog = load_json(BACKLOG_JSON, {"tasks": []})
            for t in backlog.get("tasks", []):
                mark = "x" if t.get("status") == "done" else " "
                print(f"[{mark}] #{t['id']} ({t.get('priority', 'medium')}) {t['title']}")
            return 0
        if args.task_action == "add":
            t = add_task(args.title, args.priority)
            build_readme()
            print(f"Added task #{t['id']}: {t['title']}")
            return 0
        if args.task_action == "done":
            ok = complete_task(args.id)
            render_todo_md()
            build_readme()
            print(f"Task #{args.id} marked done." if ok else f"Task #{args.id} not found.")
            return 0 if ok else 1

    if args.command == "prompt":
        if args.prompt_action == "add":
            entry = add_prompt(args.title, args.category, args.body)
            print(f"Added prompt '{entry['title']}' ({entry['category']})")
            return 0

    if args.command == "sync":
        if args.mode == "slot" and args.slot:
            print(run_slot(args.slot, do_commit=args.commit))
        else:
            for line in run_orchestrator(args.mode, args.slot, args.commit, TARGET_DAILY_CONTRIBUTIONS):
                print(line)
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
