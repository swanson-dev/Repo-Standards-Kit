# Changelog

All notable changes to the Team Repository Standards Kit are recorded here.

This project adheres to [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Semantic Versioning](https://semver.org/spec/v2.0.0.html); see
[`docs/versioning-policy.md`](./docs/versioning-policy.md).

## [Unreleased]

### Added
- `standard-retro` skill and Copilot prompt (RFC-0010, ADR-0026). Run it after a
  rough session: it gathers evidence from the conversation, the session's git
  history, and check results, then proposes ranked fixes (a check, a test, a drift
  rule, an ADR, a handoff note, or a gotcha) and applies only the ones you approve.
  Agents never start it on their own.
- `ai/gotchas.md` for lasting traps, numbered `G-N`, each with a "Retire when"
  check. `init` and `adopt` seed an empty starter, and the session-start brief
  lists every gotcha title. Existing adopters don't get the starter from
  `standards update`; the skill creates the file on the first approved gotcha.
  Add the `standard-retro` row to your own `## Available skills` index in
  `AGENTS.md` to keep the skill check quiet.
- `AGENTS.md`'s kit section points to `ai/gotchas.md` and suggests a retro after a
  rough session.
- `standards template [name]` lists the kit's templates, or prints one to stdout.
  A copy in the repo's `docs/templates/` takes priority (ADR-0027).
- `standards update --diff` previews an upgrade: it prints a unified diff of
  every file the update would change (updated files, spliced managed blocks, new
  files, and conflicts as your file against the kit's), the kit version change,
  and the summary, and writes nothing. Run `standards update` to apply.

### Changed
- `init`, `adopt` and `update` copy only the ADR, RFC and skill templates (and
  the folder README) into `docs/templates/`. The other 22 templates are served by
  `standards template`. A fresh application adopt now adds 72 files instead of 94.
  `standards update` reports the dropped copies as removed and leaves them on disk.
- `init`, `adopt` and `update` no longer copy the kit's own script tests
  (`scripts/**/test_*.py`, 16 files) into adopting repos. `standards update`
  lists them under "removed" and stops tracking them, but leaves the files in
  place; delete them by hand if you don't want them.

### Fixed
- The content, link, and external-link checks now skip `~~~` fenced blocks and a
  longer fence holding a shorter one, as the profile check and `init` already
  did, so placeholders and links inside those examples no longer raise findings.
  Fences inside blockquotes or list items (nested either way), and fences closed by a
  longer run of the same character, are skipped everywhere too. A fence closes only
  at the blockquote depth it opened in, whatever the spacing after `>`, so a nested
  example can't end it early.
  One table of cases now runs against both copies of the logic.
- The shipped `repo-standards.yml` test job runs on `ubuntu-24.04` instead of
  `ubuntu-latest`. GitHub's `ubuntu-latest` moved to 26.04, where
  `actions/setup-python` has no Python 3.9, so the py3.9 job failed before running
  any tests.

## [1.5.1] - 2026-10-20

### Fixed
- On Windows, bare `standards` no longer opens the menu when stdin or stdout is
  redirected from the `NUL` device (such as `standards < NUL`). Windows reports
  `NUL` as a terminal, so the menu guard now confirms both handles are a real
  console (via `GetConsoleMode`) and otherwise prints help and exits 2, as on any
  pipe or file.
- `standards update` now drops marker entries for files the kit no longer ships,
  so the `removed` count converges instead of being re-reported on every run. A
  `--dry-run` still changes nothing. Downstream copies of those files are left in
  place, as before.
- A corrupt `.standards-kit.json` (invalid JSON, or valid JSON that isn't an
  object) now fails every command with a clear error instead of a traceback.
  `read_marker` raises a descriptive `ValueError`, and `init`, `adopt`, `change`,
  and `update` report it and exit 2.
- `standards update` on a marker that parses but carries no profile now reports a
  clear error and exits 2 — in both normal and `--dry-run` mode, before touching
  any files — instead of raising `KeyError` after a partial update.

## [1.5.0] - 2026-10-20

### Added
- Profiles combine (ADR-0025). `standards init` and `standards adopt` take a
  comma list, such as `--profile application,data`, and requirements combine by
  the strongest tier: Required beats Expected, which beats Optional and N/A.
  `documentation` can't be combined. The marker records `profiles` and keeps
  `profile` as the first entry, and the checklist header joins names with ` + `,
  so older CLIs and checkers still read one valid profile. The profile matrix
  now lives in the CLI as data, with a test that keeps it in sync with
  `docs/STANDARDS.md`.
- A guided menu (ADR-0025). In a terminal, `standards` with no arguments reads
  the repo's state and offers numbered actions, marking one as recommended: set
  up this repo, check / fix it, update to the installed kit version (only when
  the repo is behind), change what it contains, and create an AI skill. Setup
  asks what the repo contains, suggesting answers from files such as a
  `Dockerfile` or `dbt_project.yml`, and which agents the team uses, suggesting
  the ones on this machine. It shows what it will do before running
  `standards adopt`. Enter accepts the default in brackets, and `0` means
  documentation only. Without a terminal, `standards` prints its help and
  exits 2, so CI and pipes never hang.
- `standards change --profile library,data .` changes what an adopted repo
  contains. It records the profiles, creates the docs they newly need without
  overwriting any, and updates the checklist. The kit version stays as it was.

### Changed
- `standards init` and `standards adopt` create the numbered docs the profiles
  make Required or Expected from their templates and tick them in the
  checklist, instead of leaving placeholder rows. They never overwrite an
  existing doc. The profile extras are listed in the checklist for the adopter
  to create. When a checklist already exists, `adopt`, `init --force`, and
  `change` rewrite only its `**Profile:**` line and add rows for needed docs it
  doesn't mention; the adopter's rows, waivers, and notes stay as written.
- `standards doctor` bases its recommendations on every profile a repo declares.
- The `AGENTS.md` contract and the docs speak of a repo's profiles rather than
  one profile: a doc is N/A only when it's N/A for every profile the repo
  declares.
- The `infra` profile is merged into `application` (ADR-0025). There are now
  four profiles: application (an app, service, or IaC), library, data, and
  documentation. The application column of the matrix is unchanged, and
  `docs/environments.md` is now an application extra. An IaC-only repo now
  takes application's tiers.

### Deprecated
- `infra` as a profile name. `--profile infra` and markers that still say
  `infra` are read as `application`, and `standards update` rewrites the
  marker. Checklists that still say `infra` keep passing `standards check`. The
  alias stays for at least one minor release.

## [1.4.0] - 2026-10-18

### Added
- The kit now lints and type-checks its own code: `ruff` and `mypy` config in
  `pyproject.toml`, a `dev` optional-dependency group, and a lint/type-check job
  in the (non-shipped) `kit-guards.yml` workflow. Runtime stays zero-dependency.
- `scripts/drift/drift.py` reports which docs have fallen behind the changes that
  should move them (ADR-0023). Default rules live in code, and a repo can add or
  override them under a `drift` key in `.standards-kit.json`. The changelog rule
  judges commits by conventional-commit type, and a `Docs-Unaffected:` commit
  trailer waives a commit.
- A Stop hook (`python scripts/drift/drift.py --hook`) acts on that report. In
  `enforce` mode it blocks the agent once, naming the docs that are behind, with
  top-level `decision`/`reason` JSON that Claude Code, Codex, and Copilot (VS
  Code, the CLI, and the cloud agent) all accept; the next stop goes through. On
  CI runners such as the Copilot cloud agent it blocks at most once per session,
  because that agent's engine reprompts the session for the PR description and a
  block there failed the job. In `advise` mode it only prints a reminder, and it
  never blocks when its input, its config, or git history can't be read. New adoptions
  write `hook_mode: "enforce"` to
  `.standards-kit.json`; existing adopters keep advising until they set it.
  `scripts/drift` now ships in the payload.
- A pull-request drift check: `standards check --drift-base origin/main` flags
  docs that a PR's own commits left behind, ignoring drift already on the base
  branch. A `Docs-Unaffected:` line in the PR description waives a doc for the
  whole PR, and editing the description re-runs the check. `repo-standards.yml`
  now checks out full history and runs it on pull requests, passing the PR
  description through an environment variable. Drift is an error in the kit and a
  warning by default for adopters (`"check": {"drift": "error"}` in
  `.standards-kit.json` escalates it); history that can't be read is always an
  error.
- Copilot-only repos get Copilot's own hook file. `standards init` and `standards
  adopt` take `--agents claude,copilot`, detect this machine's agents without
  the flag, and record the choice as `agents` in `.standards-kit.json`; `standards
  update` follows it. A repo that uses Claude keeps its hooks in
  `.claude/settings.json`, which Copilot in VS Code, the Copilot CLI, and the
  Copilot cloud agent also read. A Copilot-only repo gets
  `.github/hooks/standards.json` with the same Stop hooks instead. A repo never
  gets both, because every Copilot host would run each hook twice. Markers
  without `agents` keep `.claude/settings.json`.

### Changed
- The Claude Code Stop hook now runs the drift check instead of
  `scripts/changelog/check_changelog.py --check`; the drift check's changelog
  rule covers what that reminder did.
- Reused the manifest's managed-file list in `standards doctor` and removed an
  empty readiness-fixture hook from the v1 gate.
- `write_marker` now returns the marker dict it wrote, so `run_init` returns it
  directly instead of re-reading the file.

### Fixed
- `standards adopt` / `init` now raise a clear, file-named error when a payload
  partial file is missing its kit-managed block, instead of an opaque
  `AttributeError`/`TypeError` deep in the copy loop.
- Corrected stale "future Skill (Slice 2)" references in `docs/STANDARDS.md` and
  `docs/templates/README.md` to point at the shipped `standards adopt` / `init`.
- `new-adr.py` and `new-rfc.py` now print usage for `-h`/`--help` instead of
  creating an ADR or RFC titled "--help", and reject any other title that starts
  with `-`.
- The session-context brief (the SessionStart hook and
  `standard-get-session-context`) now lists only open questions. Answered and
  obsolete entries in `ai/open-questions.md` no longer appear as open.
- `standards update` now keeps adopter-owned keys in `.standards-kit.json`, such
  as the `check` severity map. It used to rewrite the marker with only the kit's
  own fields, silently resetting escalated checks back to warnings.
- The payload now ships only `.claude/settings.json` and `.claude/skills/`
  instead of all of `.claude/`. Run from a source checkout, `standards init`,
  `adopt`, and `update` copied machine-local files into adopters, such as
  `.claude/settings.local.json` and whole worktree checkouts under
  `.claude/worktrees/`, and a wheel built from such a checkout bundled them.

### Removed
- Removed the legacy `update-handoff` Claude/Copilot command aliases and the
  legacy `discovery-meeting-notes.md` template; use `standard-update-handoff`
  and `discovery-meeting-template.md` instead.

## [1.3.0] - 2026-06-17

### Added
- `standards init` and `standards adopt` now seed missing root
  `README.md` and `CHANGELOG.md` starter files while preserving existing files.
- Added an advisory `standard-update-changelog` skill surface and Stop hook
  reminder for meaningful changes that may need changelog entries.

### Fixed
- `standards check` now skips common dependency, build, and cache directories
  such as `node_modules/` when scanning markdown links.

## [1.2.0] - 2026-06-16

### Added
- Added the `documentation` repo profile for documentation/specification repos
  whose implementation lives in linked repositories.
- Added `docs/templates/source-map-template.md` as the documentation-profile
  extra for linked repos, ownership, canonical references, and sync policy.
- Added RFC-0006/ADR-0021 documenting the documentation profile decision.

## [1.1.0] - 2026-06-16

### Added
- Added `standards doctor [--recommend] [target]`, a read-only adoption health
  diagnostic that reports marker state, standards-check findings, sidecar
  conflicts, managed-region drift, and optional lane recommendations.
- Added `standards new-skill "<skill-name>" "<description>" [target]`, exposing
  the paired Claude/Copilot skill scaffolder through the packaged CLI.
- Added `standards commands` plus expanded command-help grouping for adoption,
  maintenance, diagnosis, and authoring workflows.
- Added optional AI continuity surfaces: `standard-update-handoff`,
  `standard-get-session-context`, and `standard-compact-snapshot`.
- Added `scripts/session-context/session_context.py`, a read-only context brief
  used by an advisory Claude `SessionStart` hook.
- Added `--compact-snapshot` to `scripts/update-handoff/update_handoff.py` for
  explicit pre-compaction checkpoints in `ai/handoff.md`.
- Added optional templates for discovery notes, discovery meetings, discovery
  artifact indexes, design notes, incidents, troubleshooting, and guides.
- Added RFC-0004/ADR-0019 and RFC-0005/ADR-0020 for the post-v1
  adoption-assistant and AI-continuity milestones.

### Changed
- Discovery artifact guidance is pointer-first: markdown indexes should link to
  external binaries unless a repo explicitly chooses Git LFS, release assets,
  object storage, or another deliberate storage mechanism.
- The packaged payload now includes `scripts/_doc_lib` so shipped `new-doc`
  scripts have their helper module available after install.

## [1.0.0] - 2026-06-15

### Added
- Added `tools/check_v1_readiness.py`, a release gate that validates generated
  downstream fixture repos for all four profiles through `init`, `check`,
  `update`, and a second `check`.
- Added a manual `External link check` GitHub Actions workflow for opt-in
  `standards-check --external-links` runs without making normal CI network-hard.
- Added release documentation for v1 readiness and published-package smoke
  validation.

### Changed
- Release and kit-guard workflows now run the v1 readiness gate.
- Documentation now treats v1.0.0 as the stable SemVer baseline while preserving
  historical pre-1.0 changelog notes.
- Clarified future skill scaffolding work as a public `standards new-skill`
  subcommand.

## [0.18.0] - 2026-06-15

### Added
- Added an opt-in `--external-links` standards-check mode for networked `http(s)`
  liveness checks, exposed through both the vendored script and `standards check`.
- Added an opt-in `--freshness-report` standards-check mode that prints age,
  threshold, and status for `ai/current-state.md`, `ai/next-actions.md`, and
  `ai/handoff.md`.

### Changed
- The tag-triggered release workflow now creates or updates the matching GitHub
  Release after PyPI publishing succeeds, attaching the built `dist/*` artifacts.
- `ai/` freshness warnings now cover `ai/next-actions.md` and include clearer
  age, threshold, and suggested-action details.
- Historical changelog references no longer point at placeholder external URLs;
  versions without release/tag pages use same-file changelog anchors.

## [0.17.0] - 2026-06-14

### Added
- Added a repo-local `scripts/new-doc/new-skill.py` scaffolder for paired Claude/Copilot
  skill surfaces, plus agent-readiness guidance for AI-assisted repos.

### Changed
- Simplified `docs/discovery/` to normal tracked markdown notes (ADR-0017), removing the
  capture/promote workflow, `captured/` folder, intake scaffold, discovery SessionStart hooks,
  and `promoted_to` standards check from the shipped kit payload.
- Strengthened `skill-format` checks to verify the Copilot pointer and local Claude hook script
  references, and made the update-handoff advisory name `ai/handoff.md`.

## [0.16.0] - 2026-06-02

### Added
- **Milestone roadmap in `docs/05-implementation-plan.md` (RFC-0003, ADR-0016).** The
  implementation-plan template gains a `## Roadmap` table (status `planned | active | shipped |
  dropped`, exactly-one-`active` invariant) above `## Approach`, and the existing `## Slices`
  section is scoped to the active milestone. It ships to adopters via the bundled template
  (`standards update` propagates it). The kit now dogfoods its own roadmap in
  `docs/05-implementation-plan.md`; the README table is condensed to a pointer.

### Changed
- CI workflows bumped to the Node 24 GitHub Actions majors — `actions/checkout@v6` and
  `actions/setup-python@v6` (from v4/v5, which run the now-deprecated Node 20) across
  `repo-standards.yml`, `release.yml`, and `kit-guards.yml`. The bundled `repo-standards.yml`
  ships to adopters, so `standards update` propagates the fix. `pypa/gh-action-pypi-publish`
  is a Docker action and unaffected.

## [0.15.0] - 2026-06-02

### Changed
- **`/promote-discovery` now defaults to interactive decision-shaping (ADR-0015).** Via an AI agent,
  promoting a captured note proposes candidate ADR(s)/RFC(s), interviews you for the rationale a
  template needs (context, drivers, options, the *why*), drafts the Proposed doc(s) via
  `new-adr`/`new-rfc`, then flips `status: raw → promoted`. The CLI (`promote_discovery.py`) is
  unchanged — the plain monotonic flip remains the fallback and the hook-safe standard. SKILL +
  Copilot prompt rewritten; no new code (composes existing scripts).

## [0.14.1] - 2026-06-01

### Added
- `capture-discovery` SKILL + Copilot prompt now document a **PDF fallback** for agents/environments
  that can't read PDFs directly (Copilot, scripted use): extract text with `pip install pypdf`
  first, then synthesize. The kit still ships no PDF dependency (ADR-0007) — it's caller's choice.

### Fixed
- `standards update` now delivers the discovery intake structure to repos that adopted
  before v0.14.0. The structure (`docs/discovery/.gitignore`, the four intake `.gitkeep`
  anchors, and `captured/README.md`) is reclassified from scaffold-once to **kit-tracked**,
  so `update` creates it when absent (scaffold-once files are intentionally never delivered
  on update). The top-level `docs/discovery/README.md` stays scaffold-once. Existing local
  edits to these files are preserved (conflict → `.kit-<version>` sidecar), per ADR-0010.

## [0.14.0] - 2026-06-01

### Added
- **`/capture-discovery`** — a capture stage for discovery (ADR-0014). Raw stakeholder
  source (PDFs, JSON, drafts) dropped into the `docs/discovery/{meetings,requirements,use-cases,notes}/`
  intake folders is synthesized by the agent into tracked markdown notes under
  `docs/discovery/captured/`. New stdlib script `scripts/capture-discovery/capture_discovery.py`
  (`list` / `list --check` / `new`), Claude `SKILL.md` + Copilot prompt, and a SessionStart
  `--check` hook (advisory "N uncaptured sources").
- Discovery scaffolding: `init`/`adopt` now seed the intake subfolders (tracked via `.gitkeep`,
  contents gitignored), a `captured/` output folder, and a `docs/discovery/.gitignore` that keeps
  the folders but ignores their contents — preserving "markdown only **in version control**"
  while accepting binary source material locally.
- ADR-0014 (extends ADR-0005) documenting the intake lifecycle + gitignore strategy.

### Changed
- `promote-discovery` `list` and the `discovery` standards check now operate on tracked notes
  (`captured/` + top-level) and exclude the gitignored intake folders.
- Discovery soft-landing templates and docs (`docs/discovery/README.md`, `02-architecture.md`,
  `STANDARDS.md`, `AGENTS.md`) updated for the capture → `captured/` → promote flow.

## [0.13.0] - 2026-06-01

### Added
- `LICENSE` — MIT license text (Copyright © 2026 Swanson Creative Studios). The package
  declared `license = "MIT"` in metadata but shipped no license text; this adds the actual
  grant, bundled into the wheel/sdist (`license-files = ["LICENSE"]`, METADATA `License-File`)
  and recognized by GitHub. Required before making the repository public.

## [0.12.0] - 2026-06-01

### Changed
- `README.md` — added Installation (`pipx`/`uvx`/`pip`) and a CLI Quickstart
  (`init`/`adopt`/`check`/`update`); replaced the manual-only adoption section with
  the CLI flow; refreshed the stale header and roadmap (Slices 1–6 shipped). The
  README is the PyPI long-description, so this release refreshes the package page.

## [0.11.0] - 2026-06-01

### Added
- `standards adopt [--profile …] [target]` — non-destructive adoption onto an **existing**, non-blank repo (ADR-0013, concluding RFC-0002). Keeps adopter files: a differing kit-tracked file is kept and the kit copy is written as a `<rel>.kit-<version>` sidecar; a partial file with no managed block gets the kit block appended (content preserved); one with a block is spliced to the current contract; scaffold-once seeds only when absent. Writes the marker so the repo is `update`-ready.
- `managed.extract_block()` / `managed.has_begin_marker()` helpers.
- `tests/test_adopt.py` — adopt behavior (blank→clean, conflict→sidecar, blockless AGENTS.md→append, refuse-if-adopted, adopt→update round-trip).

### Changed
- `standards init`'s collision error now points at `standards adopt` (non-destructive) instead of only offering `--force`.
- `src/standards/init.py` — shared `_seed_scaffold_once` helper used by both `init` and `adopt`.

### Notes
- RFC-0002 is **Concluded**; the blockless-partial-file case appends the kit managed block (vs. a sidecar) so adoption actually installs the contract — see ADR-0013.

## [0.10.0] - 2026-06-01

### Added
- `standards check [target]` CLI subcommand — run the standards check from the installed CLI; it locates the bundled `check.py` and runs it against the target (ADR-0012).
- `tests/test_profiles_scaffold.py` — multi-profile dogfooding gate: `standards init --profile X` must yield a repo that passes `standards check` with zero errors **and** zero warnings, for all four profiles.
- `docs/decisions/0012-…md` — ADR-0012 recording the subprocess-the-bundled-check decision.
- `docs/rfcs/0002-…/rfc.md` — RFC-0002 (Open) investigating adoption onto existing non-blank repos.
- `docs/templates/decisions-readme-template.md` — generic, link-safe decisions README seeded into adopters.

### Changed
- `standards init` now scaffolds a complete, CI-clean repo for every profile: it seeds `docs/00-overview.md`, `docs/10-glossary.md`, and the `docs/{decisions,discovery,rfcs}/README.md` folder explainers; ticks the checklist universal-core boxes and fills its metadata; and strips the leading comment + stamps the adopted date into the `ai/` starters so the freshness check passes on day one.
- `scripts/standards-check/check.py` accepts an optional `target` and exposes `run_checks()` (behavior unchanged when run with no argument).
- `docs/templates/README.md` presents scaffold-source templates as auto-seeded (clearing broken-link warnings in adopters).

### Notes
- `standards check` is implemented by subprocessing the bundled check rather than refactoring the checks into the importable package (ADR-0012); the vendored `python scripts/standards-check/check.py` path is unchanged.

## [0.9.0] - 2026-05-31

### Added
- `/standards-check` skill (Claude + Copilot) — run the checks and fix findings before pushing.
- SKILL.md <-> prompt.md parity and skills-index-drift guards in `standards-check`.
- Canonical `docs/templates/skill-template.md` + `skill-prompt-template.md`.
- An `## Available skills` index in `AGENTS.md` and an end-of-session `/standards-check` step.

### Changed
- The four existing skill wrappers polished to one consistent shape.

## [0.8.0] - 2026-05-31

### Added
- Version-coherence guard (`tools/check_version_coherence.py`) wired into a kit-only `kit-guards.yml` workflow and the release workflow (which also verifies the tag matches the version).
- `standards-check` discovery check: every `status: promoted` item must have a `promoted_to:` path that exists.

### Changed
- Handoff freshness warning tightened from 7 to 5 days; the Stop-hook nudge is louder and also fires on a stale handoff.

## [0.7.0] - 2026-05-30

### Added
- `standards-check` v2 content checks: internal link + anchor resolution, residual-placeholder lint for ADRs/RFCs, and SKILL.md format lint. New checks are errors in the kit and warnings (escalatable via `.standards-kit.json` `"check"`) in adopters.
- `scripts/standards-check/` split into a `checks/` package (structural/links/content/skills).

## [0.6.0] - 2026-05-29

### Added
- `standards update [target] [--dry-run]` — reconciles an adopted repo with the running kit version: hash-guarded overwrite of unmodified kit-tracked files, managed-block splice for partial files, `<path>.kit-<version>` sidecars on conflict, never destructive. Reports updated/spliced/added/conflicts/unchanged/removed.
- `src/standards/managed.py` — single managed-region block primitives (find/splice/hash) per ADR-0010.
- Partial/managed-region ownership class: `AGENTS.md`, `CLAUDE.md`, `.github/copilot-instructions.md` carry a kit-owned `<!-- BEGIN/END kit-managed -->` block; the rest of each file is downstream-owned.
- `docs/decisions/0010-…md` — ADR-0010 (managed-region sentinel convention).

### Changed
- `AGENTS.md` restructured: the agent contract lives in the `agents-core` managed block; repo-specifics moved to a downstream-owned `## About this repository` section.
- `init` now records partial files under the marker's `managed` table (block hash) and **refuses to overwrite pre-existing kit files with differing content** without `force` (first-init guard; closes the PR #2 data-loss gap).

### Notes
- One managed block per file (multi-block deferred). `standards set-profile` and the PyPI release workflow remain future work (Plan 3).

## [0.5.0] - 2026-05-29

### Added
- `pyproject.toml` — the kit is now a `pip`/`pipx`/`uvx`-installable package (`repo-standards-kit`), runtime zero-dependency, hatchling build backend, console entry point `standards`.
- `src/standards/` — distribution CLI: `payload`, `manifest`, `marker`, `init`, `cli` modules.
- `standards init [--profile …] [target]` — adopts the kit into a repo: vendors kit-tracked files, scaffolds `ai/` starters + `docs/STANDARDS-CHECKLIST.md` (profile-filled, copy-if-absent), writes the `.standards-kit.json` version+hash marker.
- `tests/` — distribution-package unit + CLI suite.
- `docs/decisions/0009-…md` — ADR-0009 recording the PyPI standards-CLI distribution decision (RFC-0001).

### Notes
- Marker format is JSON, not the `.standards-kit.toml` named in RFC-0001 (stdlib has no TOML writer; JSON keeps the zero-dependency stance). Recorded in ADR-0009.
- `standards update` and the partial / managed-region ownership class are deferred to Plan 2.

## [0.4.0] - 2026-05-28

### Added
- `scripts/promote-discovery/promote_discovery.py` — stdlib script with `list` subcommand (default verbose / `--check` terse for hook mode) and `promote <path> --to <target>` subcommand (flips one discovery item's `status: raw` → `promoted` and sets `promoted_to: <target>`).
- `scripts/promote-discovery/test_promote_discovery.py` — 16 stdlib `unittest` cases.
- `scripts/promote-discovery/README.md` — script contract, exit codes, invocation surfaces.
- `.claude/skills/promote-discovery/SKILL.md` — Claude Code slash command wrapper.
- `.github/prompts/promote-discovery.prompt.md` — GitHub Copilot Chat wrapper.

### Changed
- `.claude/settings.json` — added a `SessionStart` hook entry that invokes `promote-discovery list --check`. The existing `Stop` hook for `update-handoff` is unchanged.
- `AGENTS.md` — kit version 0.3.0 → 0.4.0; queued-slices section drops the Slice 2.6 entry (it shipped); Slice 3 + Slice 4 unchanged.
- `ai/current-state.md` — Slice 2.6 in What works; Slice 3 in What's in progress.

## [0.3.0] - 2026-05-28

### Added
- `scripts/update-handoff/update_handoff.py` — stdlib script with write mode (generates draft `ai/handoff.md` from git state) and `--check` mode (advisory stderr line for Claude Code Stop hook).
- `scripts/update-handoff/test_update_handoff.py` — 10 stdlib `unittest` cases.
- `scripts/update-handoff/README.md` — script contract and invocation surfaces.
- `.claude/settings.json` — Claude Code Stop hook config (kit's first hook artifact).
- `.claude/skills/update-handoff/SKILL.md` — Claude Code slash command wrapper.
- `.github/prompts/update-handoff.prompt.md` — GitHub Copilot Chat wrapper.
- `.gitignore` — added `__pycache__/` and `*.pyc` entries (Slice 2.5 pre-flight).
- `docs/decisions/0008-…md` — ADR-0008 recording the hook-invokes-script-in-check-mode pattern (companion to ADR-0007).

### Changed
- `AGENTS.md` — kit version 0.2.0 → 0.3.0; queued-slices section moves `promote-discovery` to Slice 2.6.
- `ai/current-state.md` — Slice 2.5 in What works; Slice 2.6 in What's in progress.

## [0.2.0] - 2026-05-28

### Added
- `scripts/_doc_lib/helpers.py` — internal helper functions (`repo_root`, `next_nnnn`, `slugify`, `fill_template`).
- `scripts/new-doc/new-adr.py` — scaffolds a new MADR 3.0 ADR with next NNNN, today's date, and the title.
- `scripts/new-doc/new-rfc.py` — scaffolds a new RFC folder with `rfc.md`, next NNNN, and today as `opened`.
- `scripts/new-doc/test_helpers.py` and `scripts/new-doc/test_cli.py` — stdlib `unittest` coverage.
- `.claude/skills/new-adr/SKILL.md` and `.claude/skills/new-rfc/SKILL.md` — Claude Code wrappers.
- `.github/prompts/new-adr.prompt.md` and `.github/prompts/new-rfc.prompt.md` — GitHub Copilot Chat wrappers.
- `docs/decisions/0007-…md` — ADR-0007 recording the wrapper-over-script form factor (produced as the dogfooded smoke test).

### Changed
- `AGENTS.md` — kit version bumped to 0.2.0; out-of-scope section moves Hooks to Slice 2.5.
- `ai/open-questions.md` — Q-1 marked `answered`.

## [0.1.0] — 2026-05-28

Initial Slice 1 release: templates and standards content.

### Added

- `docs/STANDARDS.md` — authoritative spec covering repo profiles, tiered doc
  requirements (Required / Expected / Optional / N/A), the `ai/` directory
  contract, ADR/RFC/discovery rules, the AGENTS.md pattern, the waiver
  mechanism, and the v1 standards check workflow specification.
- `AGENTS.md` — canonical agent contract (root). Thin `CLAUDE.md` and
  `.github/copilot-instructions.md` pointers added per ADR 0006.
- Four repo profiles: `application`, `library`, `infra`, `data`. Profile
  matrix governs Required/Expected/Optional/N/A per numbered doc.
- 21 templates under `docs/templates/`:
  - ADR (MADR 3.0), RFC.
  - Discovery soft-landing templates (`discovery-meeting-notes`,
    `discovery-use-case`).
  - 11 numbered-doc skeletons (`overview` through `glossary`).
  - 4 `ai/` starters (`current-state`, `next-actions`, `open-questions`,
    `handoff`).
  - 3 profile extras (`versioning-policy`, `environments`, `data-contract`).
  - Per-repo governance templates (`STANDARDS.md.template`,
    `STANDARDS-CHECKLIST.md.template`).
- Bootstrap ADRs 0001–0006 capturing every Slice 1 design decision:
  - 0001 Record architecture decisions.
  - 0002 Adopt MADR 3.0 as the ADR format.
  - 0003 Adopt a repo-profile model with tiered doc requirements.
  - 0004 Define the `ai/` directory as committed, shared, rolling state.
  - 0005 Split discovery and RFCs into separate folders.
  - 0006 Adopt the AGENTS.md pattern with thin tool-specific pointers.
- `docs/discovery/`, `docs/rfcs/`, `docs/decisions/`, `docs/templates/`
  folder READMEs explaining each folder's contract.
- The kit applies its own `library` profile to itself: `docs/00-overview.md`,
  `02-architecture.md`, `04-api-and-integrations.md`, `07-testing.md`,
  `08-security-and-compliance.md`, `10-glossary.md`, `versioning-policy.md`,
  and `ai/*.md` (all four).
- `.github/pull_request_template.md` with a Standards Impact block.
- `.github/workflows/repo-standards.yml` invoking
  `scripts/standards-check/check.py` — a stdlib-only Python script
  implementing the v1 standards check (universal core, profile, waivers,
  `ai/` freshness, ADR + RFC filename and status).

### Notes for adopters (pre-1.0)

- The kit is **pre-1.0**. MINOR bumps may include breaking changes.
- Slice 2 (AI Skills + Hooks), Slice 3 (distribution), and Slice 4 (deeper CI)
  are queued. Their work may move cells in the profile matrix, change the v1
  standards-check rules, or introduce new artifact types. Pin a version.

[1.5.1]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v1.5.1
[1.5.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v1.5.0
[1.4.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v1.4.0
[1.3.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v1.3.0
[1.2.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v1.2.0
[1.1.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v1.1.0
[1.0.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v1.0.0
[0.18.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v0.18.0
[0.17.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v0.17.0
[0.16.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v0.16.0
[0.15.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v0.15.0
[0.14.1]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v0.14.1
[0.14.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v0.14.0
[0.13.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v0.13.0
[0.12.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v0.12.0
[0.11.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v0.11.0
[0.10.0]: #0100---2026-06-01
[0.9.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v0.9.0
[0.8.0]: #080---2026-05-31
[0.7.0]: #070---2026-05-30
[0.6.0]: #060---2026-05-29
[0.5.0]: #050---2026-05-29
[0.4.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v0.4.0
[0.3.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v0.3.0
[0.2.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v0.2.0
[0.1.0]: https://github.com/swanson-dev/Repo-Standards-Kit/releases/tag/v0.1.0
