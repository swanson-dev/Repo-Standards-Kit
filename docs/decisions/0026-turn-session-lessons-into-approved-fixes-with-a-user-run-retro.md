---
status: Accepted
date: 2026-12-08
deciders: Josh Swanson
consulted: Claude (RFC-0010 trial retro)
informed: Repo-Standards-Kit adopters
---

# 0026. Turn session lessons into approved fixes with a user-run retro

## Context and Problem Statement

The kit records what happened (handoff, changelog, ADRs) and, since [ADR-0023](./0023-enforce-doc-and-continuity-upkeep-with-block-once-stop-hooks-and-a-drift-map.md), makes sure it gets recorded. Nothing makes sure the same problem doesn't come back. The handoff's "Don't do" list comes closest, but it mixes lasting traps, temporary notes, and personal preferences, and it is rewritten every session.

[RFC-0010](../rfcs/0010-how-should-the-kit-turn-session-lessons-into-lasting-improvements/rfc.md) designed a retrospective and ran one trial on a real session. The question is how the kit turns session lessons into lasting, shared improvements without bloating agent instructions or letting agents rewrite their own rules unreviewed.

## Decision Drivers

- `AGENTS.md` loads into every agent's context, so it stays short.
- An agent must not change its own rules without review.
- Every agent host must be able to run it, not only Claude Code.
- Prefer a check or a deletion over more text.
- Lessons are shared through git; personal preferences stay out of the repo.

## Considered Options

- **Keep the handoff's "Don't do" list only.** No new surface, but lasting traps survive only if each session copies them forward.
- **A hook that runs a retro every session.** Automatic, but costs tokens on every session and produces noise.
- **A user-run `standard-retro` skill with `ai/gotchas.md`.** The user runs it after a rough session; it proposes, the user approves.

## Decision Outcome

Chosen option: **a user-run `standard-retro` skill with `ai/gotchas.md`**, because it adds the missing learning step while keeping every change reviewed and `AGENTS.md` short.

- **User-run.** The skill sets `disable-model-invocation: true`. The end-of-session checklist in `AGENTS.md` suggests running it after a rough session. No hook runs it.
- **Evidence only.** Inputs are the current conversation, the session's `git log` and diff, check and test results, the handoff, and `ai/gotchas.md`. Stored transcripts of past sessions are not read, because only Claude Code keeps them in a readable form. Every finding cites a failed check, a redone commit, a declined command, or a user correction, or it is dropped.
- **Proposals only.** Findings are ranked by severity, each routed to an artifact the kit already has (a check or test, a drift rule, an ADR, `ai/open-questions.md`, the handoff, `ai/gotchas.md`, a deletion, a pointer in `docs/00-overview.md`, or the kit's own repo). Personal preferences are never written to the repo. The agent applies only what the user approves.
- **`ai/gotchas.md`.** Lasting traps are numbered `G-N`, with When, Trap, Instead, Retire when, and Seen fields. `init` and `adopt` seed an empty starter. The session-start brief lists every title. Entries never go stale and are deleted once their "Retire when" check exists.
- **Promotion threshold.** A lesson goes to the handoff's "Don't do" list the first time. It moves to `ai/gotchas.md` when it comes back in a later session, which includes being copied forward into a later handoff.
- **`AGENTS.md`.** The kit's managed section carries one pointer to `ai/gotchas.md` and the retro line. A retro never edits `AGENTS.md`.

### Consequences

- **Good:** Lessons that keep coming back get a permanent, numbered home and a path to retirement by a check.
- **Good:** Every rule change is approved by a person and backed by evidence.
- **Bad:** It only helps when someone runs it.
- **Bad:** Existing adopters get the skill on `standards update` but not the `ai/gotchas.md` starter (scaffold-once files are seeded only by `init`/`adopt`); the skill creates the file on the first approved gotcha. They also need to add the skill's row to their own `## Available skills` index.
- **Neutral:** A retro of a past session sees user corrections only where the handoff recorded them.

## More Information

- Related RFC: `docs/rfcs/0010-how-should-the-kit-turn-session-lessons-into-lasting-improvements/` (concluded 2026-12-08). The trial is in its `artifacts/trial-retro-2026-12-08.md`.
- Related: ADR-0023 (block-once Stop hooks and the drift map), ADR-0020 (AI continuity commands).
- Implementation: milestone M10 — Retrospectives in `docs/05-implementation-plan.md`.
