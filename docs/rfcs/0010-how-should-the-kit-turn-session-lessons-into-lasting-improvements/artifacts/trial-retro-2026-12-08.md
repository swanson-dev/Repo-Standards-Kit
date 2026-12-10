# Trial retro: the M9 and v1.5.1 session (2026-10-19 to 2026-10-20)

Run on 2026-12-08 with the draft `standard-retro` skill, as RFC-0010's trial.

- **Session reviewed:** `cad6c53^..bc1e6bc` (M9 slices 1 to 3, the v1.5.0 release, and the v1.5.1 code-review patch).
- **Inputs:** `git log --stat` and commit messages for that range, `ai/handoff.md` and its history (`git log -S`), the current tree, and `python tools/run_tests.py` plus `python scripts/standards-check/check.py`. No transcripts.
- **Applied:** the owner approved all five on 2026-12-08. Gotcha numbers changed on the way: G-2 and G-4 below were retired by tests (one already existed), so the file holds G-1 and G-3, renumbered G-1 and G-2.

## Proposals, ranked

### 1. One shared test table for "examples are not content" (high)

- **Finding:** the same kind of bug, an example in a comment, fence, or code span being read or edited as the real thing, was fixed three times in two days, each time in a different copy of the logic.
- **Evidence:** handoff's M9 slice 3 notes (Codex found comment and inline-code examples edited in `reconcile_checklist` and read by the structural check, then doubled-backtick spans); `f11d0ec` (structural check); `af7bee0` (fenced blocks in `init.py` and the structural check, found by Copilot's PR review).
- **Still open:** three copies of the regex exist today: `src/standards/init.py` (`HIDDEN_RE`), `checks/structural.py` (inline in the profile parse), and `checks/_text.py` (`strip_code_and_comments`). The `_text.py` copy, which the content and link checks use, still skips neither `~~~` fences nor doubled-backtick spans.
- **Goes to:** a test. One table of example inputs run against all three implementations, so a fix to one fails the others until they match. (They can't share code: adopters get `scripts/` without the `standards` package.)

### 2. Add `.gitattributes` (high)

- **Finding:** CRLF checkouts broke a scripted edit in the 2026-10-15 session, and RFC-0010 recorded the fix. Seven weeks later it is still missing.
- **Evidence:** RFC-0010 Findings ("No `.gitattributes`"); no `.gitattributes` in the tree on 2026-12-08.
- **Goes to:** an automated guardrail: `* text=auto eol=lf` in the kit's own repo. Shipping one to adopters is a separate call.

### 3. Promote four lasting traps to `ai/gotchas.md` (medium)

Each has been copied forward in the handoff's "Don't do" list across several sessions, so each passes the promotion rule (back in a later session).

| Gotcha | In "Don't do" since | Retire when |
|---|---|---|
| G-1: Join profiles with ` + `, not commas, in the checklist header | 2026-10-15 (`0833bb6`) | the oldest supported checker reads the whole list |
| G-2: Don't mix top-level `decision`/`reason` with `hookSpecificOutput` | 2026-10-15 (`014924e`) | a hook-output test asserts the two never appear together |
| G-3: Never ship hooks in both `.claude/settings.json` and `.github/hooks/` | 2026-10-16 (`6453e71`) | a standards check flags a repo that has both |
| G-4: A Stop hook must not write into the working tree | 2026-10-16 | a drift-hook test asserts the tree is unchanged after `--hook` |

- **Goes to:** `ai/gotchas.md`, then deleted from the handoff. G-2 and G-4 look cheap to retire with a test right away, which the skill prefers over text.

### 4. Remove a personal preference from the repo (medium)

- **Finding:** "Don't delete files without asking; `rm` was declined twice" is the owner's own preference, not a repo fact.
- **Evidence:** in the handoff since 2026-10-14 (`eb9215a`).
- **Goes to:** delete from the handoff; suggest the owner's own agent memory instead.

### 5. Clear stale notes about the parked ADR-0022 branch (low)

- **Finding:** three "Don't do" lines and next action 3 refer to `feat/adr-0022-daily-changelog-grouping`, which isn't on GitHub (only `main` is).
- **Evidence:** `gh api repos/swanson-dev/Repo-Standards-Kit/branches` lists only `main`.
- **Goes to:** ask the owner whether the branch still exists locally. If not, delete those lines and free ADR-0022.

## Looked at and left alone

- **Windows terminal detection was fixed twice in one PR** (`a67e7bc`, then `c5d81c7`). Tests now cover it and it happened in one session only, so no gotcha: the check already does the job.
- **Each release needed two or three follow-up `chore(ai)` commits.** No failure or rework came of it, so there is no evidence and it is dropped.

## What the trial showed

- Every finding could cite a commit, a handoff line, or the tree. Git history and the handoff were enough for a past session; transcripts weren't needed.
- The routing table placed every finding; none needed a new destination.
- "Already in Don't do from an earlier session" was easy to check with `git log -S` and picked out exactly the lines that read as lasting.
- Limit: a past session has no live conversation, so corrections from the user show up only where the handoff recorded them.
