---
mode: agent
description: After a rough session, turn evidence-backed lessons into ranked proposals for checks, docs, and ai/gotchas.md; apply only what the user approves.
---

# standard-retro

Follow `.claude/skills/standard-retro/SKILL.md`. In short: gather evidence from
this conversation, the session's `git log`/`git diff`, and check and test results;
drop any finding without evidence; route each finding to a check, test, drift
rule, ADR, `ai/open-questions.md`, the handoff's "Don't do" list, or
`ai/gotchas.md` (never `AGENTS.md`, never personal preferences); present a ranked
list of proposals; apply only the ones the user approves.
