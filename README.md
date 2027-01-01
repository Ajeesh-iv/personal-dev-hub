# Personal Dev Hub — @Ajeesh-iv

Connected personal engineering workspace, knowledge vault, live tech radar, and automated daily GitHub activity engine linked to [`github.com/Ajeesh-iv`](https://github.com/Ajeesh-iv).

<div align="center">
  <img src="./tracker/status-badge.svg" width="100%" alt="Personal Dev Hub Live Status" />
</div>

> **Last Synced:** `2027-01-02 05:05 IST` (`2027-01-01 23:35 UTC`) • **Daily Target:** `10+` contributions/day • **Today's Completed Sync Modules:** `12 / 12`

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
| 📓 **Daily Journal** | IST/UTC engineering log, deep-work checkpoints & quick notes | [`journal/2027-01-01.md`](./journal/2027-01-01.md) |
| ✅ **Task Board** | Personal engineering priorities & completed backlog | [`tasks/TODO.md`](./tasks/TODO.md) |
| 🧠 **AI Prompt Vault** | Curated & custom prompt templates for daily engineering | [`prompts/README.md`](./prompts/README.md) |
| ⚡ **Snippet Library** | Reusable Python, TypeScript & PowerShell utilities | [`snippets/SPOTLIGHT.md`](./snippets/SPOTLIGHT.md) |
| 🥋 **Daily Katas** | Rotating micro-patterns & architecture takeaways | [`katas/daily-kata.md`](./katas/daily-kata.md) |
| 📡 **Tech & AI Pulse** | Daily Hacker News, Dev.to & framework release digest | [`feeds/2027-01-01.md`](./feeds/2027-01-01.md) |
| 📊 **Portfolio Tracker** | Live repo stats, contribution streak & metadata audit | [`tracker/PORTFOLIO.md`](./tracker/PORTFOLIO.md) |

## Open Priorities

- [ ] **#1** `[HIGH]` Maintain 10+ daily engineering updates & commits
- [ ] **#2** `[MEDIUM]` Add clear descriptions to older public GitHub repositories
- [ ] **#3** `[MEDIUM]` Document reusable AI prompt & TypeScript patterns in Personal Dev Hub
- [ ] **#4** `[HIGH]` Update repo descriptions

## Today's AI & Engineering Pulse

- **HN (79▲):** [Ask HN: What tools are you using to avoid AI lock in?](https://news.ycombinator.com/item?id=51147014)
- **HN (88▲):** [Detecting speech without AI in just 18 KiB of C](https://arxiv.org/abs/2612.49265)
- **HN (831▲):** [localhost has automatic subdomains](https://charemza.name/blog/posts/development/tips/subdomains-of-localhost/)
- **HN (260▲):** [The frustrations of Show HN in the AI age](https://timjansen.id/p/feed/post/21)
- **HN (361▲):** [Ask HN: What career will you switch to when AI replaces developers?](https://news.ycombinator.com/item?id=51146328)
- **Dev.to (❤️ 38):** [I rebuilt India's monuments in three.js with Claude Opus 5.6, and now they have weather](https://dev.to/amananandrai/i-rebuilt-indias-monuments-in-threejs-with-claude-opus-56-and-now-they-have-weather-enp)
- **Dev.to (❤️ 32):** [Show DEV: You Broke readme-common-sense v1.4.0 — Here's Everything Fixed in v1.5.0](https://dev.to/necoz/show-dev-you-broke-readme-common-sense-v140-heres-everything-fixed-in-v150-48g5)
- **Dev.to (❤️ 6):** [I never believed in portfolios. Then I saw a clay frog.](https://dev.to/supriya-kotturu/i-never-believed-in-portfolios-then-i-saw-a-clay-frog-fml)

## Automated Daily Cadence (10+ Contributions/Day)

- **Cloud Scheduler:** [`.github/workflows/daily-hub-sync.yml`](./.github/workflows/daily-hub-sync.yml) runs every 2 hours (`17 */2 * * *` UTC) and performs late-day catch-up automatically so every UTC day records at least `10` commits under `Ajeesh-iv`.
- **Local Windows Sync:** `scripts/local_sync.ps1` keeps `d:\git hub` pulled, synced, and backed up via Windows Task Scheduler.
- **Profile Integration:** Linked directly from [`github.com/Ajeesh-iv`](https://github.com/Ajeesh-iv).
