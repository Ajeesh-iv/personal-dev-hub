# Daily Engineering Katas & Micro-Patterns

- **Current Focus (2027-01-02):** [React — Derived State Without useEffect](./daily-kata.md)
- **Takeaway:** Compute filtered lists and totals directly during render (or `useMemo` when expensive) instead of syncing extra state via `useEffect`.

## Rotation Index

1. **TypeScript — Exhaustive State Machines** — Use `never` in a `default` branch so adding a union variant fails compilation immediately instead of silently skipping runtime states.
2. **Python — Structured Concurrency with TaskGroup** — Prefer `async with asyncio.TaskGroup()` over raw `gather()` so sibling tasks cancel cleanly when one fails.
3. **Git — Surgical Bug Hunting with Bisect** — Automate `git bisect run <test-cmd>` to isolate regressions across hundreds of commits in O(log N) runs.
4. **AI Agents — Schema-Validated Tool Outputs** — Constrained JSON schemas + deterministic validation retries cut downstream agent parsing failures dramatically.
5. **Web Performance — Exponential Backoff with Full Jitter** — Always combine retry backoff with random jitter to prevent synchronized thundering-herd retries against APIs.
6. **SQL — Window Functions Over Self-Joins** — Replace correlated subqueries or self-joins with `ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ...)` for single-pass ranking.
7. **React — Derived State Without useEffect** — Compute filtered lists and totals directly during render (or `useMemo` when expensive) instead of syncing extra state via `useEffect`.
