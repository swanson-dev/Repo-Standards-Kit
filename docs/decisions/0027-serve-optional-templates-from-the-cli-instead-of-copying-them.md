---
status: Accepted
date: 2026-12-09
deciders: Josh Swanson
consulted: Claude (adoption review, 2026-12-09)
informed: adopters (via CHANGELOG)
---

# 0027. Serve optional templates from the CLI instead of copying them

## Context and Problem Statement

A fresh `standards adopt --profile application` added 110 files to a one-file repo. That diff is the main reason a new team would back out of trying the kit. 27 of those files were templates in `docs/templates/`. Setup already creates the docs a repo's profiles need from those templates, so most of the copies are never opened. The owner wants the file count cut without a reduced "lite" profile. [RFC-0008](../rfcs/0008-how-should-the-kit-split-and-distribute-its-repo-content-and-agent-tooling/rfc.md) covers removing the copied scripts and skills, but not the templates.

## Decision Drivers

- A smaller first diff for new adopters, with the full profile kept.
- The in-repo `new-adr`, `new-rfc` and `new-skill` scripts must keep working without the CLI, because scripts stay in repos until the RFC-0008 plugin ships (owner's choice, 2026-12-09).
- A team must still be able to customize a template for its repo.

## Considered Options

- **Option A**: keep copying every template (status quo).
- **Option B**: copy only the templates the in-repo scripts read, and serve the rest through `standards template <name>`. A repo's own copy in `docs/templates/` takes priority.
- **Option C**: serve every template from the CLI, including ADR, RFC and skill skeletons.

## Decision Outcome

Chosen option: **Option B**. It removes 22 of the 27 template copies while every in-repo script keeps working without the CLI.

### Consequences

- **Good:** a fresh application adopt drops from 94 files to 72, on top of the script-test cut in the same release. The check still passes with 0 errors and 0 warnings.
- **Good:** a team customizes a template by saving it under its kit filename in `docs/templates/`.
- **Bad:** starting an optional-lane or discovery doc now needs the `standards` CLI (or `uvx`). Agents are pointed at `standards template` in `AGENTS.md`.
- **Neutral:** existing adopters keep their copies. `standards update` reports the 22 dropped templates as removed and stops tracking them, but doesn't delete anything.

## More Information

- Related ADRs: 0009 (vendored-copy distribution, narrowed here), 0019 (optional knowledge lanes).
- Related RFC: `docs/rfcs/0008-how-should-the-kit-split-and-distribute-its-repo-content-and-agent-tooling/`. When the plugin ships, Option C becomes possible, because the scripts that read the ADR, RFC and skill templates will leave repos too.
