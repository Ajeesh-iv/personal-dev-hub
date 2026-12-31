# Personal Dev Hub — @Ajeesh-iv

Connected personal engineering workspace, knowledge vault, live tech radar, and automated daily GitHub activity engine linked to [`github.com/Ajeesh-iv`](https://github.com/Ajeesh-iv).

<div align="center">
  <img src="./tracker/status-badge.svg" width="100%" alt="Personal Dev Hub Live Status" />
</div>

> **Last Synced:** `2026-12-31 10:09 IST` (`2026-12-31 04:39 UTC`) • **Daily Target:** `10+` contributions/day • **Today's Completed Sync Modules:** `3 / 12`

## Quick Personal Commands

```powershell
# Check live status & today's contribution progress
python hub.py status

# Log a personal engineering note to today's journal
python hub.py note "Shipped new feature" --tag build

# Manage your personal task board
python hub.py task add "Review PRs & refactor API"
python hub.py task done 1

# Add a reusable AI prompt to your vault
python hub.py prompt add "Debug FastAPI" --category Python --body "Trace async DB session leaks..."

# Commit & push local changes in one command
.\push.cmd "feat: add new notes"
```

## Workspace Map

| Module | Purpose | Live File |
| --- | --- | --- |
| 📓 **Daily Journal** | IST/UTC engineering log, deep-work checkpoints & quick notes | [`journal/2026-12-31.md`](./journal/2026-12-31.md) |
| ✅ **Task Board** | Personal engineering priorities & completed backlog | [`tasks/TODO.md`](./tasks/TODO.md) |
| 🧠 **AI Prompt Vault** | Curated & custom prompt templates for daily engineering | [`prompts/README.md`](./prompts/README.md) |
| ⚡ **Snippet Library** | Reusable Python, TypeScript & PowerShell utilities | [`snippets/SPOTLIGHT.md`](./snippets/SPOTLIGHT.md) |
| 🥋 **Daily Katas** | Rotating micro-patterns & architecture takeaways | [`katas/daily-kata.md`](./katas/daily-kata.md) |
| 📡 **Tech & AI Pulse** | Daily Hacker News, Dev.to & framework release digest | [`feeds/2026-12-31.md`](./feeds/2026-12-31.md) |
| 📊 **Portfolio Tracker** | Live repo stats, contribution streak & metadata audit | [`tracker/PORTFOLIO.md`](./tracker/PORTFOLIO.md) |

## Open Priorities

- [ ] **#1** `[HIGH]` Maintain 10+ daily engineering updates & commits
- [ ] **#2** `[MEDIUM]` Add clear descriptions to older public GitHub repositories
- [ ] **#3** `[MEDIUM]` Document reusable AI prompt & TypeScript patterns in Personal Dev Hub
- [ ] **#4** `[HIGH]` Update repo descriptions

## Today's AI & Engineering Pulse

- **HN (1009▲):** [Ladybird is now available for Windows](https://ladybird.org/posts/windows-alpha/)
- **HN (858▲):** [How LLMs work, an intuitive and visual guide](https://www.jonathanlhuang.com/llms/)
- **HN (457▲):** [Shrooms.md – recreational drugs for your agent](https://github.com/xraymemory/shrooms.md)
- **HN (71▲):** [Oooops they did it again [video]](https://streaming.media.ccc.de/40c3/relive/d9a83535-ae20-5d7c-bef6-634fcabc78d6)
- **HN (172▲):** [A rare portrait of the newsroom on the night the Titanic sank](https://www.nytimes.com/interactive/2026/12/09/world/titanic-sinking-news-coverage-1912.html)
- **Dev.to (❤️ 29):** [My AI agent said it cleared two queues. It never made the call.](https://dev.to/aws-builders/my-ai-agent-said-it-cleared-two-queues-it-never-made-the-call-5bg)
- **Dev.to (❤️ 49):** [OpenAI's researchers couldn't say what their own AI agents decided](https://dev.to/ndcodes/openais-researchers-couldnt-say-what-their-own-ai-agents-decided-116g)
- **Dev.to (❤️ 14):** [Pip Gets a Toolbelt: A Storybook Guide to AI Agent Tools, MCP and Permissions](https://dev.to/amananandrai/pip-gets-a-toolbelt-a-storybook-guide-to-ai-agent-tools-mcp-and-permissions-16jl)

## Automated Daily Cadence (10+ Contributions/Day)

- **Cloud Scheduler:** [`.github/workflows/daily-hub-sync.yml`](./.github/workflows/daily-hub-sync.yml) runs every 2 hours (`17 */2 * * *` UTC) and performs late-day catch-up automatically so every UTC day records at least `10` commits under `Ajeesh-iv`.
- **Local Windows Sync:** `scripts/local_sync.ps1` keeps `d:\git hub` pulled, synced, and backed up via Windows Task Scheduler.
- **Profile Integration:** Linked directly from [`github.com/Ajeesh-iv`](https://github.com/Ajeesh-iv).
