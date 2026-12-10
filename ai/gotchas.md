<!--
ai/gotchas.md — lasting traps in this repo, numbered G-N so commits and docs can cite them.
The session-start brief lists every title; open this file when a title matches your task.
Add an entry only through `standard-retro`, once a lesson from the handoff's "Don't do"
list comes back in a later session. Never put personal preferences here.
Delete an entry once the check named in "Retire when" exists. Entries never go stale.

Format:

## G-1: <Short title of the trap>
- **When:** <the situation in which it bites>
- **Trap:** <what goes wrong, and why>
- **Instead:** <what to do>
- **Retire when:** <the check, test, or change that would make this entry unnecessary>
- **Seen:** <YYYY-MM-DD, YYYY-MM-DD>
-->

# Gotchas

## G-1: Join profiles with " + " in the checklist header, not commas

- **When:** writing or editing the `**Profile:**` line in `docs/STANDARDS-CHECKLIST.md`, by hand or in code.
- **Trap:** checkers older than v1.5.0 keep only the first word, so `application, data` reads as the invalid profile `application,` and fails their structural check.
- **Instead:** write `application + data`; that's what `init` and `change` write.
- **Retire when:** the oldest checker the kit supports reads the whole list (the next major version can drop the old reading).
- **Seen:** 2026-10-15, 2026-10-19, 2026-12-08

## G-2: Ship hook config in only one of `.claude/settings.json` and `.github/hooks/`

- **When:** changing which hook files `init`, `adopt`, or `update` write, or adding a live hook file to this repo.
- **Trap:** every Copilot host reads both files and runs each hook twice (RFC-0007 test B2). A live `.github/hooks/` in the kit's own repo does the same here.
- **Instead:** let `manifest.hook_file(agents)` pick one file. The Copilot file's source stays at `docs/templates/copilot-hooks.json`.
- **Retire when:** a standards check flags a repo that has hook config in both places.
- **Seen:** 2026-10-16, 2026-10-20, 2026-12-08
