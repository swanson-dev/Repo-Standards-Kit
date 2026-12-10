# Team Repository Standards Kit

A versioned, opinionated set of documentation standards and templates that any repository on the team can adopt. The kit's goal is to keep documentation lean, durable, and useful for both humans and AI-assisted development workflows.

- **Distributed as:** the [`repo-standards-kit`](https://pypi.org/project/repo-standards-kit/) package on PyPI — a zero-dependency `standards` CLI.
- **Authoritative spec:** [`docs/STANDARDS.md`](./docs/STANDARDS.md)
- **Agent contract:** [`AGENTS.md`](./AGENTS.md)
- **Version history:** [`CHANGELOG.md`](./CHANGELOG.md)

## Installation

The kit installs as a command-line tool. Use whichever installer you prefer:

```sh
pipx install repo-standards-kit     # recommended (isolated install)
# or
uvx repo-standards-kit standards --version   # run without installing
# or
pip install repo-standards-kit
```

This puts a `standards` command on your PATH. Verify it:

```sh
standards --version
```

The runtime is **stdlib-only** (Python 3.9+) — no third-party dependencies.

## Quickstart

```sh
# Guided: in a terminal, with no arguments, a menu walks you through setup,
# checks, updates, changing what the repo contains, and new AI skills:
standards

# Adopt the kit into a NEW or empty repo (greenfield):
standards init --profile library .

# Adopt into an EXISTING repo (non-destructive — keeps your files,
# writes <file>.kit-<version> sidecars on conflict):
standards adopt --profile application .

# Verify a repo against the standards (use in CI):
standards check .

# Pull in a newer kit version later (non-destructive reconcile):
standards update .

# Change what an adopted repo contains (creates any newly needed docs):
standards change --profile library,data .

# Diagnose adoption health and optional next lanes:
standards doctor --recommend .

# List the kit's templates, or start a doc from one:
standards template
standards template incident > support/incidents/2026-01-01-db-outage.md

# Scaffold a paired Claude/Copilot AI skill:
standards new-skill review-docs "Review docs before shipping"

# See the public command list:
standards commands

# Print the standard AI session context brief:
python scripts/session-context/session_context.py

# Capture a compact pre-compaction checkpoint:
python scripts/update-handoff/update_handoff.py --compact-snapshot --force
```

Pick the profiles that fit the repo: `application` (including IaC) | `library` | `data` | `documentation`. Combine them with a comma, as in `--profile application,data`; `documentation` stands alone. Each profile has its own Required / Expected / Optional / N/A doc matrix, and combined profiles take the strongest tier — see [`docs/STANDARDS.md`](./docs/STANDARDS.md). Setup creates the docs your profiles make Required or Expected and ticks them in the checklist.

- **`init`** is for blank/clean repos; it refuses if kit-owned files already exist with different content (it points you at `adopt`).
- **`adopt`** is for repos that already have their own README, docs, or CI; it never clobbers — it keeps your files, sidecars true conflicts, and appends/splices the kit's managed block into an existing `AGENTS.md`.
- Both seed missing `README.md` and `CHANGELOG.md` starter files, but preserve existing ones.
- Both write a `.standards-kit.json` marker so `standards update` can keep you current.

## What this kit gives you

1. A **standard folder layout** that scales across repo types.
2. Four **repo profiles** (application, library, data, documentation) with explicit Required / Expected / Optional / N/A doc requirements. A repo can combine them, such as application + data, and takes the strongest tier.
3. A **guided setup menu**: run `standards` with no arguments in a terminal. It asks what the repo contains and which agents the team uses, then creates and ticks the docs the repo needs.
4. A defined contract for the **`ai/` directory** — four files that carry session-to-session context.
5. **MADR 3.0 ADRs** with a defined lifecycle.
6. **RFCs** for time-boxed technical investigations (separate from raw discovery intake).
7. Lightweight conventions for **`docs/discovery/`** — keep stakeholder, research, and reconnaissance notes as normal tracked markdown.
8. A **PR template** that asks the right questions about documentation, ADRs, AI context, and operational impact.
9. A **`STANDARDS-CHECKLIST.md`** with a waiver mechanism so absences are explicit, not silent.
10. A **CI check** (`standards check`) that enforces the structural minimum plus content-level lints, and flags docs a pull request left behind (`--drift-base`).
11. **AI Skills + hooks** (Claude Code + Copilot) for ADRs, RFCs, handoffs, changelog reminders, and running the check, plus a Stop hook that blocks once when docs fall behind the changes that should update them.
12. A read-only **adoption doctor** (`standards doctor`) for marker health, check findings, sidecar conflicts, managed-region drift, and optional lane recommendations.
13. Optional **knowledge-lane templates** for discovery notes, meetings, artifact indexes, design notes, incidents, troubleshooting, and guides.
14. Optional **AI continuity commands** for session context, compact snapshots, standard handoff refreshes, and changelog updates. After a rough session you can also run `standard-retro`: it proposes evidence-backed fixes, preferring a check or test over a new rule, and records lasting traps in `ai/gotchas.md` only with your approval.

## The information flow

```
docs/discovery/    →    docs/rfcs/        →    docs/decisions/    →    docs/0X-*.md
(early context)         (investigated)          (decided)               (synthesized & durable)
notes, reqs,            time-boxed,             MADR 3.0 ADRs,          PRD, architecture,
use cases               spawn-or-abandon        immutable               runbook, etc.
```

## Adopting without the CLI

If you'd rather adopt by hand (or want the full detail of what the CLI does), the manual process is documented in [`docs/STANDARDS.md`](./docs/STANDARDS.md): copy `docs/templates/`, pick a profile, fill in `docs/STANDARDS.md` + `docs/STANDARDS-CHECKLIST.md`, seed missing `README.md` and `CHANGELOG.md`, seed `ai/*.md` from `docs/templates/ai-starters/`, adopt the `.github/` workflow + PR template, and point your AI tools at `AGENTS.md`.

For AI-assisted repos, use the agent-readiness checklist in [`docs/STANDARDS.md`](./docs/STANDARDS.md#agent-readiness-checklist) to confirm the agent contract, handoff files, skill pairs, and standards check are in a trustworthy state.

Discovery artifacts are pointer-first: use markdown indexes that link to external
files by default. Commit raw binaries only when the local repo has an explicit
policy such as Git LFS, release assets, object storage, or another deliberate
storage mechanism.

## Documentation philosophy

Keep documentation lean but scalable. Add durable docs when they improve onboarding, implementation, review, operations, traceability, or decision quality. Do not create documents only because a structure exists — that's why the kit uses **Required / Expected / Optional** rather than a single rigid required-doc list.

## Roadmap

All six foundational slices are **shipped** and the kit is released through v1.1.0. The living roadmap — the active
milestone and what's planned next — and the full shipped-slice history now live in
[`docs/05-implementation-plan.md`](./docs/05-implementation-plan.md). Design rationale is
captured as ADRs under [`docs/decisions/`](./docs/decisions/) and investigations under
[`docs/rfcs/`](./docs/rfcs/).
