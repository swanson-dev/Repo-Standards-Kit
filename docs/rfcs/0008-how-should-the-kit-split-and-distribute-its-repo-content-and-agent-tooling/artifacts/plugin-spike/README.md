# RFC-0008 plugin spike: host checks

This folder holds a throwaway plugin for the three checks that keep [RFC-0008](../../rfc.md) Open:

1. **Copilot cloud agent:** does it load skills and hooks from a plugin declared in `.github/copilot/settings.json`?
2. **Codex plugin hooks:** do hooks bundled in a marketplace-installed plugin run, and what trust prompt gates them?
3. **Double hook runs:** with the plugin installed, do VS Code and the Copilot CLI also run a repo hook file, so that each hook runs twice?

## What's here

| Path | Purpose |
|---|---|
| `.claude-plugin/marketplace.json` | A one-plugin marketplace named `standards-spike`. |
| `plugin/.claude-plugin/plugin.json` | The `standards-spike` plugin manifest. |
| `plugin/skills/spike-check/SKILL.md` | A skill that writes `spike-skill-ack.txt` and replies `SKILL-ACK standards-spike`. |
| `plugin/hooks/hooks.json` | SessionStart and Stop hooks that run `spike_hook.py plugin`. |
| `plugin/hooks/spike_hook.py` | Logs every run to `plugin-spike-hook.log` in the working directory. Stop blocks once, asking for `PLUGIN-SPIKE-ACK <source> <event>`. Tests: `python plugin/hooks/test_spike_hook.py`. |
| `repo-files/` | Repo-side files that individual checks add: hook configs that run `spike_hook.py repo`, and the cloud agent's plugin declaration. |

The `source` field in each log line (`plugin` or `repo`) shows which config ran the hook. Two lines for the same stop means the hook ran twice.

## One-time setup

1. Create a new private GitHub repo, for example `plugin-spike-test`.
2. Copy `.claude-plugin/` and `plugin/` from this folder into the root of the new repo.
3. Copy `plugin/hooks/spike_hook.py` to the new repo's root too. The repo-side hooks run it from there.
4. In `repo-files/.github/copilot/settings.json`, replace `OWNER` with your GitHub login. Don't copy anything from `repo-files/` yet; each check says what to add.
5. Commit and push. Make sure Python is on PATH as `python` on every machine you test with.

Delete `plugin-spike-hook.log` and `spike-skill-ack.txt` between checks.

## Check 1: Copilot cloud agent

1. Copy `repo-files/.github/copilot/settings.json` into the test repo. Add no repo hook files. Push.
2. Open an issue: *"Run the spike-check skill. Before you finish, commit every file in the repo root, including plugin-spike-hook.log."* Assign it to Copilot.
3. When the PR appears, check:
   - **Skill loaded:** the PR adds `spike-skill-ack.txt`.
   - **Plugin SessionStart hook ran:** the PR's `plugin-spike-hook.log` has a `"source": "plugin", "event": "SessionStart"` line.
   - **Plugin Stop hook ran:** the session log (the PR's **View session**) shows a `PLUGIN-SPIKE-ACK plugin ...` reply after a blocked stop. That reply might not show up in the log text, which happened in RFC-0007 test C. If so, a second agent turn right after the block counts.
4. If nothing loaded, check the job log for marketplace or plugin errors. Note them, because the `extraKnownMarketplaces` format here mirrors Claude Code's and isn't confirmed for Copilot.

## Check 2: Codex plugin hooks

1. Clone the test repo locally, with no `repo-files/`.
2. Run `codex plugin marketplace add OWNER/plugin-spike-test` (a local path to the clone also works), then `codex plugin add standards-spike@standards-spike`.
3. **Interactive:** start `codex` in the clone. Trust the folder when asked. Note any "Hooks need review" prompt, its exact wording, and whether `/hooks` lists the plugin's hooks. Approve them.
4. Ask: *"Run the spike-check skill, then stop."*
5. Check:
   - `spike-skill-ack.txt` exists, so the skill loaded.
   - `plugin-spike-hook.log` has `plugin` lines for SessionStart and Stop, so the plugin hooks ran. `plugin_root` shows whether `CLAUDE_PLUGIN_ROOT` was set.
   - Codex replied `PLUGIN-SPIKE-ACK plugin Stop`, so it honored the block.
6. **Non-interactive:** clear the log and run `codex exec "Run the spike-check skill, then stop."` without `--dangerously-bypass-hook-trust`. Note whether the hooks run once you've approved them in step 3.

## Check 3: Double hook runs (VS Code and Copilot CLI)

Each host runs twice: once with only the plugin, and once with the plugin plus a repo hook file.

**VS Code**

1. Make sure `chat.plugins.enabled` is on. Run **Chat: Open Customizations**, choose **Browse**, then **Configure Marketplaces**, and add `OWNER/plugin-spike-test`. Install `standards-spike` from it. **Chat: Install Plugin from Source** with the repo URL also works.
2. **Plugin only:** open the clone with no repo hook files. In agent mode, ask *"Run the spike-check skill, then stop."* Count the Stop lines in the log by `source`.
3. **Plugin + `.github/hooks/standards.json`:** copy `repo-files/.github/hooks/standards.json` into the clone, reload the window, clear the log, and repeat.
4. **Plugin + `.claude/settings.json`:** remove the previous file, copy in `repo-files/.claude/settings.json`, reload, clear the log, and repeat.

**Copilot CLI**

1. Run `copilot plugin marketplace add OWNER/plugin-spike-test` and `copilot plugin install standards-spike@standards-spike`. Inside the CLI, `/plugin` works too.
2. Repeat steps 2 to 4 above with `copilot -p "Run the spike-check skill, then stop."` from the clone.

For each run, the log tells you which hooks fired: only `plugin` lines, `plugin` and `repo` lines for the same stop (the double run), or only `repo` lines.

## Results

Fill this in as you go. The RFC concludes from it.

| Check | Host and version | Setup | Skill loaded | Plugin hooks ran | Repo hook ran | ACK seen | Notes |
|---|---|---|---|---|---|---|---|
| 1 | Copilot cloud agent | plugin via `.github/copilot/settings.json` | | | n/a | | |
| 2 | Codex CLI (interactive) | plugin | | | n/a | | trust prompt: |
| 2 | Codex CLI (`exec`) | plugin, hooks approved | | | n/a | | |
| 3 | VS Code | plugin only | | | n/a | | |
| 3 | VS Code | plugin + `.github/hooks/` | | | | | |
| 3 | VS Code | plugin + `.claude/settings.json` | | | | | |
| 3 | Copilot CLI | plugin only | | | n/a | | |
| 3 | Copilot CLI | plugin + `.github/hooks/` | | | | | |
| 3 | Copilot CLI | plugin + `.claude/settings.json` | | | | | |
