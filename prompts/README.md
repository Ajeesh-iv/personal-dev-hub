# Personal AI Prompt Engineering Vault

> Updated: `2026-12-30 16:43 IST` (`2026-12-30 11:13 UTC`)

## Today's Spotlight Prompt — Python Asyncio Concurrency & Timeout Guard (`Python`)

```text
Audit async tasks for unbounded concurrency, missing timeouts, swallowed cancellations, and blocking I/O on the event loop. Refactor using asyncio.TaskGroup and explicit Semaphores.
```

## Full Prompt Library (8)

### Pragmatic System Architecture Review (`Architecture`)
- ID: `arch-review`
- Template: Review this architecture for failure modes, data consistency boundaries, latency bottlenecks, and unnecessary complexity. Propose the simplest production-ready change with concrete trade-offs.

### TypeScript Discriminated Union Refactor (`TypeScript`)
- ID: `ts-strict-refactor`
- Template: Replace loose optional boolean flags with an exhaustive discriminated union and helper type guards. Preserve public API types and eliminate any 'as any' casts.

### RAG Chunking & Retrieval Diagnostics (`AI Engineering`)
- ID: `rag-eval`
- Template: Analyze why retrieved context missed the user query. Separate chunk-boundary loss, embedding mismatch, and reranking failures, then suggest measurable retrieval improvements.

### Next.js App Router Waterfall Audit (`Frontend`)
- ID: `nextjs-perf`
- Template: Inspect server/client boundaries, sequential data fetches, bundle weight, and suspense boundaries. Prioritize fixes that cut TTFB and Largest Contentful Paint first.

### Python Asyncio Concurrency & Timeout Guard (`Python`)
- ID: `py-async-debug`
- Template: Audit async tasks for unbounded concurrency, missing timeouts, swallowed cancellations, and blocking I/O on the event loop. Refactor using asyncio.TaskGroup and explicit Semaphores.

### Postgres Query Plan & Index Tuner (`Databases`)
- ID: `sql-index-plan`
- Template: Given this SQL query and EXPLAIN ANALYZE output, identify sequential scans, bad row estimates, or N+1 loops. Recommend a minimal composite/partial index and verify write overhead.

### High-Signal Edge-Case Test Matrix (`Testing`)
- ID: `edge-case-tests`
- Template: List the highest-risk boundary conditions, concurrency races, empty/null inputs, and retry failures for this module, then generate deterministic unit tests without brittle mocks.

### API & Auth Threat Model Checklist (`Security`)
- ID: `security-threat-check`
- Template: Trace untrusted inputs through auth checks, SQL/command calls, SSRF surfaces, and secret handling. Flag concrete exploit paths and minimal remediations.
