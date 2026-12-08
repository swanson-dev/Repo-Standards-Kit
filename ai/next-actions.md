---
last_updated: 2026-12-08
---

# Next Actions

1. **Close out M8 (shipped in v1.4.0)** - test D (Codex's interactive trust flow) is still a manual run; the steps are in RFC-0007's `artifacts/spike-results.md`. Shipping Codex hook config waits on RFC-0008's plugin.
2. **Run RFC-0008's checks** - cloud-agent plugin skills and `agentStop`, Codex marketplace-plugin hooks, and whether `.claude/skills` show as slash commands in VS Code and Copilot CLI. Then conclude RFC-0008 and write ADR-0024.
3. **Land the parked ADR-0022 branch** - it isn't on GitHub (only `main` was there on 2026-12-08); push it from the machine that has it, then open a PR for `feat/adr-0022-daily-changelog-grouping`. It also carries the managed `AGENTS.md` simplification; split it first if atomic history matters.
4. **Finish M10 (retrospectives)** - review the `standard-retro` draft PR, flip ADR-0026 to Accepted, and choose which proposals in RFC-0010's `artifacts/trial-retro-2026-12-08.md` to apply (shared example-hiding test table, `.gitattributes`, four gotchas, removing the `rm` preference and stale ADR-0022 notes).
5. **Validate the documentation profile in one real docs-only repo** - confirm the `source-map` extra and profile matrix fit a repo whose implementation lives elsewhere.
6. **Pilot `standards doctor --recommend` and `standard-get-session-context` in one real downstream repo** - capture whether recommendations and context summaries are useful, noisy, or missing important signals.
