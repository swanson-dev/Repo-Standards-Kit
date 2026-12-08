---
name: standard-retro
description: After a rough session, turn evidence-backed lessons into ranked proposals for checks, docs, and ai/gotchas.md; apply only what the user approves.
disable-model-invocation: true
---

# standard-retro

## When to invoke

Only when the user asks for it, usually after a rough session: a redone change, a
failed check, a declined command, or a correction from the user. Never start it
on your own.

## Gather evidence

Use only inputs every agent host has:

- the current conversation;
- the session's commits and changes: `git log --stat` and `git diff` since the
  session started (ask the user for the starting commit if it isn't clear);
- check and test results: `python scripts/standards-check/check.py` and the
  repo's test command;
- `ai/handoff.md` (its "Don't do" list) and `ai/gotchas.md`.

Don't read stored transcripts of past sessions.

## Find lessons

Look for repeated work, mistakes a script could have caught, docs that fell out
of date, decisions nobody recorded, things that were hard to find, instructions
that changed nothing, and dead ends that came back.

Every finding cites its evidence: a failed check, a reverted or redone commit, a
declined command, or a correction from the user. Drop any finding without
evidence. If a second agent is available, have it review the list before you
present it.

## Route each finding

| Finding | Proposal |
|---|---|
| A mistake a script could catch | a standards check or a test |
| Docs fell out of date | a drift rule in `.standards-kit.json` |
| A decision was made | an ADR (`new-adr`) |
| An unresolved disagreement | an entry in `ai/open-questions.md` |
| A dead end, first time | a line in the handoff's "Don't do" list |
| A dead end already in "Don't do" or seen in an earlier session | a numbered entry in `ai/gotchas.md` |
| An out-of-date or useless instruction or gotcha | delete it |
| Something was hard to find | a pointer in `docs/00-overview.md` |
| A personal preference | nothing in the repo; suggest the user's own agent memory |
| A bug in the kit itself | an issue or fix in the kit's repository |

Prefer a check or a deletion over new text. Never propose edits to `AGENTS.md`:
its kit section belongs to `standards update`, and lasting lessons go in
`ai/gotchas.md` instead. Also look for gotchas whose "Retire when" check now
exists, and propose deleting them.

## Present proposals

Show a numbered list ranked by severity. For each: the finding, its evidence,
where it goes, and the exact change. Then stop and ask which to apply.

## After the user answers

Apply only the approved proposals. A new gotcha takes the next free `G-N` number
and fills every field of the format at the top of `ai/gotchas.md` (create the
file from `docs/templates/ai-starters/gotchas.md` if it is missing). Report what
changed and what was skipped.
