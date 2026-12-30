"""Personal AI prompt engineering vault, daily coding katas, and snippet spotlight."""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

from .config import ROOT_DIR, ensure_dirs, load_json, now_ist, now_utc, save_json, utc_date_str

PROMPTS_DIR = ROOT_DIR / "prompts"
KATAS_DIR = ROOT_DIR / "katas"
SNIPPETS_DIR = ROOT_DIR / "snippets"

PROMPT_SEED: list[dict[str, str]] = [
    {
        "id": "arch-review",
        "title": "Pragmatic System Architecture Review",
        "category": "Architecture",
        "prompt": (
            "Review this architecture for failure modes, data consistency boundaries, latency bottlenecks, "
            "and unnecessary complexity. Propose the simplest production-ready change with concrete trade-offs."
        ),
    },
    {
        "id": "ts-strict-refactor",
        "title": "TypeScript Discriminated Union Refactor",
        "category": "TypeScript",
        "prompt": (
            "Replace loose optional boolean flags with an exhaustive discriminated union and helper type guards. "
            "Preserve public API types and eliminate any 'as any' casts."
        ),
    },
    {
        "id": "rag-eval",
        "title": "RAG Chunking & Retrieval Diagnostics",
        "category": "AI Engineering",
        "prompt": (
            "Analyze why retrieved context missed the user query. Separate chunk-boundary loss, embedding mismatch, "
            "and reranking failures, then suggest measurable retrieval improvements."
        ),
    },
    {
        "id": "nextjs-perf",
        "title": "Next.js App Router Waterfall Audit",
        "category": "Frontend",
        "prompt": (
            "Inspect server/client boundaries, sequential data fetches, bundle weight, and suspense boundaries. "
            "Prioritize fixes that cut TTFB and Largest Contentful Paint first."
        ),
    },
    {
        "id": "py-async-debug",
        "title": "Python Asyncio Concurrency & Timeout Guard",
        "category": "Python",
        "prompt": (
            "Audit async tasks for unbounded concurrency, missing timeouts, swallowed cancellations, and blocking I/O "
            "on the event loop. Refactor using asyncio.TaskGroup and explicit Semaphores."
        ),
    },
    {
        "id": "sql-index-plan",
        "title": "Postgres Query Plan & Index Tuner",
        "category": "Databases",
        "prompt": (
            "Given this SQL query and EXPLAIN ANALYZE output, identify sequential scans, bad row estimates, or N+1 loops. "
            "Recommend a minimal composite/partial index and verify write overhead."
        ),
    },
    {
        "id": "edge-case-tests",
        "title": "High-Signal Edge-Case Test Matrix",
        "category": "Testing",
        "prompt": (
            "List the highest-risk boundary conditions, concurrency races, empty/null inputs, and retry failures for this module, "
            "then generate deterministic unit tests without brittle mocks."
        ),
    },
    {
        "id": "security-threat-check",
        "title": "API & Auth Threat Model Checklist",
        "category": "Security",
        "prompt": (
            "Trace untrusted inputs through auth checks, SQL/command calls, SSRF surfaces, and secret handling. "
            "Flag concrete exploit paths and minimal remediations."
        ),
    },
]

KATA_ROTATION: list[dict[str, str]] = [
    {
        "topic": "TypeScript — Exhaustive State Machines",
        "takeaway": "Use `never` in a `default` branch so adding a union variant fails compilation immediately instead of silently skipping runtime states.",
        "example": "type Status = { kind: 'idle' } | { kind: 'ok'; data: string } | { kind: 'err'; msg: string };",
    },
    {
        "topic": "Python — Structured Concurrency with TaskGroup",
        "takeaway": "Prefer `async with asyncio.TaskGroup()` over raw `gather()` so sibling tasks cancel cleanly when one fails.",
        "example": "async with asyncio.TaskGroup() as tg:\n    t1 = tg.create_task(fetch_a())\n    t2 = tg.create_task(fetch_b())",
    },
    {
        "topic": "Git — Surgical Bug Hunting with Bisect",
        "takeaway": "Automate `git bisect run <test-cmd>` to isolate regressions across hundreds of commits in O(log N) runs.",
        "example": "git bisect start HEAD v1.0.0 && git bisect run pytest tests/test_core.py",
    },
    {
        "topic": "AI Agents — Schema-Validated Tool Outputs",
        "takeaway": "Constrained JSON schemas + deterministic validation retries cut downstream agent parsing failures dramatically.",
        "example": "Validate model JSON with strict schema checks before mutating external state.",
    },
    {
        "topic": "Web Performance — Exponential Backoff with Full Jitter",
        "takeaway": "Always combine retry backoff with random jitter to prevent synchronized thundering-herd retries against APIs.",
        "example": "delay = random.uniform(0, min(cap_s, base_s * (2 ** attempt)))",
    },
    {
        "topic": "SQL — Window Functions Over Self-Joins",
        "takeaway": "Replace correlated subqueries or self-joins with `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)` for single-pass ranking.",
        "example": "SELECT * FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY created_at DESC) rn FROM events) t WHERE rn = 1;",
    },
    {
        "topic": "React — Derived State Without useEffect",
        "takeaway": "Compute filtered lists and totals directly during render (or `useMemo` when expensive) instead of syncing extra state via `useEffect`.",
        "example": "const visible = useMemo(() => items.filter(x => x.active), [items]);",
    },
]


def _day_index(date_str: str) -> int:
    parsed = dt.date.fromisoformat(date_str)
    return parsed.toordinal()


def sync_prompt_vault() -> str:
    """Ensure prompt catalog exists, spotlight today's prompt, and render prompts/README.md."""
    ensure_dirs()
    PROMPTS_DIR.mkdir(parents=True, exist_ok=True)
    catalog_path = PROMPTS_DIR / "catalog.json"
    catalog = load_json(catalog_path, {"prompts": PROMPT_SEED})
    prompts = catalog.get("prompts") or PROMPT_SEED
    today = utc_date_str()
    spotlight = prompts[_day_index(today) % len(prompts)]

    catalog["prompts"] = prompts
    catalog["spotlight_id"] = spotlight["id"]
    catalog["updated_utc"] = now_utc().strftime("%Y-%m-%d %H:%M UTC")
    save_json(catalog_path, catalog)

    lines = [
        "# Personal AI Prompt Engineering Vault",
        "",
        f"> Updated: `{now_ist().strftime('%Y-%m-%d %H:%M IST')}` (`{catalog['updated_utc']}`)",
        "",
        f"## Today's Spotlight Prompt — {spotlight['title']} (`{spotlight['category']}`)",
        "",
        "```text",
        spotlight["prompt"],
        "```",
        "",
        f"## Full Prompt Library ({len(prompts)})",
        "",
    ]
    for item in prompts:
        lines.extend(
            [
                f"### {item['title']} (`{item['category']}`)",
                f"- ID: `{item['id']}`",
                f"- Template: {item['prompt']}",
                "",
            ]
        )
    (PROMPTS_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8")
    return f"Updated prompt vault spotlight: {spotlight['title']}"


def add_prompt(title: str, category: str, body: str) -> dict[str, str]:
    """Add a new prompt template to prompts/catalog.json and regenerate prompts/README.md."""
    ensure_dirs()
    catalog_path = PROMPTS_DIR / "catalog.json"
    catalog = load_json(catalog_path, {"prompts": PROMPT_SEED})
    slug = "-".join(title.lower().split())[:32].strip("-") or "custom-prompt"
    entry = {"id": slug, "title": title.strip(), "category": category.strip(), "prompt": body.strip()}
    catalog.setdefault("prompts", []).append(entry)
    save_json(catalog_path, catalog)
    sync_prompt_vault()
    return entry


def sync_daily_kata() -> str:
    """Publish today's rotating engineering kata note to katas/."""
    ensure_dirs()
    KATAS_DIR.mkdir(parents=True, exist_ok=True)
    today = utc_date_str()
    kata = KATA_ROTATION[_day_index(today) % len(KATA_ROTATION)]
    updated_ist = now_ist().strftime("%Y-%m-%d %H:%M IST")
    updated_utc = now_utc().strftime("%Y-%m-%d %H:%M UTC")

    daily_lines = [
        f"# Daily Engineering Kata — {today}",
        "",
        f"> Refreshed: `{updated_ist}` (`{updated_utc}`)",
        "",
        f"## {kata['topic']}",
        "",
        f"**Key Principle:** {kata['takeaway']}",
        "",
        "```",
        kata["example"],
        "```",
        "",
    ]
    (KATAS_DIR / "daily-kata.md").write_text("\n".join(daily_lines), encoding="utf-8")

    readme_lines = [
        "# Daily Engineering Katas & Micro-Patterns",
        "",
        f"- **Current Focus ({today}):** [{kata['topic']}](./daily-kata.md)",
        f"- **Takeaway:** {kata['takeaway']}",
        "",
        "## Rotation Index",
        "",
    ]
    for idx, item in enumerate(KATA_ROTATION, 1):
        readme_lines.append(f"{idx}. **{item['topic']}** — {item['takeaway']}")
    readme_lines.append("")
    (KATAS_DIR / "README.md").write_text("\n".join(readme_lines), encoding="utf-8")
    return f"Published daily kata: {kata['topic']}"


def sync_snippet_spotlight() -> str:
    """Index all snippet files under snippets/ and highlight today's snippet."""
    ensure_dirs()
    SNIPPETS_DIR.mkdir(parents=True, exist_ok=True)
    files = sorted(
        p for p in SNIPPETS_DIR.rglob("*")
        if p.is_file() and p.name not in ("README.md", "SPOTLIGHT.md")
    )
    today = utc_date_str()
    updated_ist = now_ist().strftime("%Y-%m-%d %H:%M IST")
    updated_utc = now_utc().strftime("%Y-%m-%d %H:%M UTC")

    lines = [
        "# Reusable Code Snippet Library",
        "",
        f"> Indexed: `{updated_ist}` (`{updated_utc}`)",
        "",
        f"Total indexed snippets: `{len(files)}`",
        "",
    ]
    for path in files:
        rel = path.relative_to(SNIPPETS_DIR).as_posix()
        lines.append(f"- [`{rel}`](./{rel})")
    lines.append("")
    (SNIPPETS_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8")

    if files:
        chosen = files[_day_index(today) % len(files)]
        rel = chosen.relative_to(SNIPPETS_DIR).as_posix()
        ext = chosen.suffix.lstrip(".") or "text"
        code = chosen.read_text(encoding="utf-8", errors="replace").strip()
        spotlight_lines = [
            f"# Snippet Spotlight — {today}",
            "",
            f"> Selected: `{rel}` • Updated `{updated_ist}` (`{updated_utc}`)",
            "",
            f"```{ext}",
            code,
            "```",
            "",
        ]
        (SNIPPETS_DIR / "SPOTLIGHT.md").write_text("\n".join(spotlight_lines), encoding="utf-8")
        return f"Spotlighted snippet {rel} ({len(files)} indexed)"

    (SNIPPETS_DIR / "SPOTLIGHT.md").write_text("# Snippet Spotlight\n\n_No snippets added yet._\n", encoding="utf-8")
    return "Indexed 0 snippets"
