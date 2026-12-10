# `docs/templates/`

Starter templates for every artifact the kit ships.

An adopting repo keeps only the four templates its own scripts read: the ADR,
RFC, and paired skill skeletons below. Every other template stays in the
`standards` package. Print one with `standards template <name>`, and list them
all with `standards template`. To customize a template for your repo, save it
here under its kit filename; `standards template` and the scripts then use your
copy instead of the kit's.

```sh
standards template incident > support/incidents/2026-01-01-db-outage.md
```

`standards adopt` (existing repos) and `standards init` (empty repos) create the
docs your profiles need from these templates for you.

## What's here

### Decision artifacts (kept in the repo)
- [`adr-template.md`](./adr-template.md) — MADR 3.0 Architecture Decision Record.
- [`rfc-template.md`](./rfc-template.md) — Time-boxed technical investigation.

### Skill skeletons (kept in the repo)
- [`skill-template.md`](./skill-template.md) — Claude `SKILL.md` skeleton.
- [`skill-prompt-template.md`](./skill-prompt-template.md) — Copilot `.prompt.md` skeleton.

Create skill surfaces as pairs: `.claude/skills/<name>/SKILL.md` and
`.github/prompts/<name>.prompt.md` should share the same kebab-case name,
same one-line description, and the same core invocation guidance. Add the name
to `AGENTS.md` `## Available skills` so agents can discover it. Example index
row: ``| `review-docs` | Review docs before shipping |``.

### Discovery soft-landing templates (optional)
- `discovery-note`, `discovery-meeting`, `discovery-use-case`
- `discovery-artifact` — pointer-first index for external artifacts; do not commit raw binaries by default.

Hand-authored discovery notes from these templates are normal tracked markdown files under `docs/discovery/`. Link them from any structured doc, RFC, or ADR they later inform.

### Optional knowledge lanes
- `design` — for optional `docs/design/` notes.
- `incident` — for optional `support/incidents/` notes.
- `troubleshooting` — for optional `support/troubleshooting/` notes.
- `guide` — for optional `support/guides/` docs.

These folders are not scaffolded by default. Create them when they fit the repo,
or let `standards doctor --recommend` point out likely candidates.

### Numbered-doc skeletons (`docs/00–10`)
Setup creates the ones your profiles make Required or Expected. For the rest:
- `overview` → `docs/00-overview.md` (seeded automatically at adoption).
- `prd` → `docs/01-prd.md`
- `architecture` → `docs/02-architecture.md`
- `data-model` → `docs/03-data-model.md`
- `api-and-integrations` → `docs/04-api-and-integrations.md`
- `implementation-plan` → `docs/05-implementation-plan.md`
- `runbook` → `docs/06-runbook.md`
- `testing` → `docs/07-testing.md`
- `security` → `docs/08-security-and-compliance.md`
- `deployment` → `docs/09-deployment.md`
- `glossary` → `docs/10-glossary.md` (seeded automatically at adoption).

### Profile-specific extras
- `versioning-policy` — library profile.
- `environments` — application profile.
- `data-contract` — data profile (one per dataset).
- `source-map` — documentation profile.

### Seeded automatically at adoption
- `ai-starters/*.md` → `ai/current-state.md`, `ai/next-actions.md`, `ai/open-questions.md`, `ai/gotchas.md`, `ai/handoff.md`
- `repo-readme` → `README.md`, `changelog` → `CHANGELOG.md`
- `STANDARDS-CHECKLIST` → `docs/STANDARDS-CHECKLIST.md`
- `STANDARDS` → a lightweight per-repo `docs/STANDARDS.md` pointer, if you want one.

### Hook config
- `copilot-hooks.json` → `.github/hooks/standards.json`, only when the repo's
  `agents` is just `copilot`. Repos that use Claude get `.claude/settings.json`
  instead, which Copilot also reads. See `docs/STANDARDS.md` § "Optional AI
  continuity hooks".

## Convention

Every template uses **HTML comments** (`<!-- ... -->`) for authoring guidance. This way the rendered document starts clean — the guidance is visible only in source view (and to AI agents that read the raw markdown).

## What to do when adopting

See `docs/STANDARDS.md` § "Adopting the kit in a new repo".
