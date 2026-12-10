# Repo Standards Kit

Rules for AI coding agents that get **enforced**, not just written down, and that you can **upgrade** like any other dependency.

Most agent rule files are a markdown file that sits in the repo and hopes to be read. This kit gives your repo the same rules (`AGENTS.md`, ADRs, a handoff file for the next session) and then backs them up three ways:

- **Enforced.** A Stop hook tells the agent it isn't done while docs lag behind its changes, and `standards check` fails CI on the same drift.
- **Drift-detected.** The check knows which docs each change should touch, and `standards doctor` tells you when someone edited the kit-owned parts of a file.
- **Upgradeable.** The kit is versioned. `standards update --diff` shows exactly what a new version changes before you accept it, and your own edits are never overwritten.

It's one zero-dependency Python CLI (`pip install repo-standards-kit`), and it works with Claude Code and GitHub Copilot.

## Before and after

An agent adds an API endpoint, commits `feat(api): add refunds endpoint`, and says it's finished. It never touched the changelog or the API doc.

**Without the kit**, nothing notices. The rule "update the docs when you change the API" is in a file the agent may or may not have read, and the gap surfaces weeks later.

**With the kit**, the agent's Stop hook blocks it before it can hand back:

```text
Not done yet: these docs are behind the changes that should update them.
- CHANGELOG.md: feat(api): add refunds endpoint
- docs/04-api-and-integrations.md: feat(api): add refunds endpoint
Update each doc now, or reply in one line why it is unaffected and add a
`Docs-Unaffected: doc-name (reason)` trailer when you commit.
```

And if the change reaches a pull request anyway, CI catches it:

```text
$ standards check --drift-base origin/main .
Standards check: 2 error(s), 0 warning(s)
  ERROR  [drift] CHANGELOG.md is behind this PR's changes: feat(api): add refunds endpoint
  ERROR  [drift] docs/04-api-and-integrations.md is behind this PR's changes: feat(api): add refunds endpoint
```

The agent either updates the docs or records, in the commit, why they didn't need it. Either way the decision is on the record. (Both outputs above are real runs against a freshly adopted repo. In an adopting repo drift findings start as warnings; add `"check": {"drift": "error"}` to `.standards-kit.json` to fail the build.)

## Upgrades you can review

When a new kit version ships, upgrade the CLI and preview the change before anything is written:

```text
$ pipx upgrade repo-standards-kit
$ standards update --diff .
--- a/AGENTS.md
+++ b/AGENTS.md
@@ -20,7 +20,7 @@
 ## End-of-session contract

-Before you finish a session:
+Before you finish a session that produced meaningful change:
 ...
[preview] kit 1.4.0 -> 1.5.1
[preview] standards update: updated=0, spliced=3, added=1, conflicts=0, unchanged=45, removed=0
Nothing was written. Run `standards update` to apply these changes.
```

Then `standards update .` applies it. The rules for what changes:

- Files you never edited are updated in place.
- In shared files such as `AGENTS.md`, only the kit's marked block is replaced. Everything you wrote around it stays.
- Files you edited are kept as they are. The kit's new version is written next to them as `<file>.kit-<version>` for you to merge.

## Install

```sh
pipx install repo-standards-kit     # recommended (isolated install)
# or
uvx --from repo-standards-kit standards --version   # run without installing
# or
pip install repo-standards-kit
```

The runtime is stdlib-only Python 3.9+.

## Quickstart

```sh
# Guided setup: in a terminal, with no arguments, a menu walks you through it.
standards

# Or directly. Existing repo (keeps your files, writes sidecars on conflict):
standards adopt --profile application .
# New or empty repo:
standards init --profile library .

# Check the repo (use this in CI; the adopted workflow already does):
standards check .

# Preview, then apply, a newer kit version:
standards update --diff .
standards update .

# Diagnose adoption health and suggest next steps:
standards doctor --recommend .

# List the optional templates, or start a doc from one:
standards template
standards template incident > support/incidents/2026-01-01-db-outage.md

# Change what the repo contains, scaffold an AI skill, list all commands:
standards change --profile library,data .
standards new-skill review-docs "Review docs before shipping"
standards commands
```

Pick the profiles that fit: `application` (including IaC), `library`, `data`, or `documentation`. Combine them with a comma, as in `--profile application,data` (`documentation` stands alone). Each profile marks every doc as Required, Expected, Optional, or N/A, and combined profiles take the strongest tier. Setup creates the docs your profiles need. See [`docs/STANDARDS.md`](./docs/STANDARDS.md).

`init` refuses if kit files already exist with different content and points you at `adopt`. `adopt` never overwrites: it keeps your files, writes sidecars for true conflicts, and adds the kit's block to an existing `AGENTS.md`. Both write a `.standards-kit.json` marker so `update` knows what you have.

## What's in the box

- **An agent contract.** `AGENTS.md` is the single source for every agent, with thin `CLAUDE.md` and Copilot pointers. It sets a reading order and an end-of-session checklist.
- **Session continuity.** Four `ai/` files (handoff, current state, next actions, open questions) carry context from one session to the next, with hooks that load the brief at session start and remind the agent to write the handoff at the end.
- **Decision records.** MADR 3.0 ADRs and time-boxed RFCs, with naming and status rules the check validates.
- **The check.** `standards check` covers the required structure, broken links, leftover template placeholders, skill format, ADR and RFC status, a stale handoff, and PR doc drift (`--drift-base`).
- **Hooks and skills** for Claude Code and Copilot: new ADR, new RFC, handoff, changelog, session context, and running the check.
- **`standard-retro`**, a user-run skill for after a rough session. It proposes evidence-backed fixes, preferring a check or test over a new rule, and records lasting traps in `ai/gotchas.md` only with your approval.
- **A PR template and checklist** with a waiver line, so a skipped doc is a recorded decision rather than a silent gap.
- **Optional templates** for discovery notes, design notes, incidents, troubleshooting, and guides, served by `standards template`.

## Adopting without the CLI

You can adopt by hand. The manual process is in [`docs/STANDARDS.md`](./docs/STANDARDS.md), and the [agent-readiness checklist](./docs/STANDARDS.md#agent-readiness-checklist) confirms the result is in a trustworthy state. You lose `update`, so upgrades become a manual merge.

## Project status

Current release: **v1.5.1**. See [`CHANGELOG.md`](./CHANGELOG.md) for what's shipped and unreleased, and [`docs/05-implementation-plan.md`](./docs/05-implementation-plan.md) for the roadmap. Design decisions are ADRs in [`docs/decisions/`](./docs/decisions/), and investigations are RFCs in [`docs/rfcs/`](./docs/rfcs/). This kit follows its own standards.
