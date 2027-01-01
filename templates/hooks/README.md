# Interjection hooks for Claude Code (optional)

<!-- rule:HK-01 -->
## What they do

- `UserPromptSubmit` shows time from `date` and previews unread input without marking it read. Follow HF-07 on every natural wake even if the host sends no prompt event. Saving wakes nobody.
- `Stop` never blocks. At most one `systemMessage` per session and file state for pending reads or a missing marker. Silent during `stop_hook_active` and for unread changes.

<!-- rule:HK-02 -->
## Switch them on

Only the user switches them on; loading the skill never does.

1. Add the two entries from [`settings-hooks.json`](settings-hooks.json) to `~/.claude/settings.json` (all projects) or `.claude/settings.json` (one project). Keep existing entries under `UserPromptSubmit` and `Stop` and extend the lists. Adjust the path if the skill lives elsewhere.
2. `/hooks` shows whether both are loaded.
3. Start worker sessions in the same folder with `WARM_HANDOFF_HOOKS=aus` ("off"), or they are shown the interjections too.

Set `ZWISCHENRUFE_DATEI` to the active RTF. Otherwise the hook looks for `_zwischenrufe-*.rtf` and `_zwischenrufe-*.md` in the project root. It ignores symlinks and considers saves within 48 hours of the newest match, including the boundary. With one candidate it previews unread input. With several it lists only their paths, newest first, and skips the Stop reminder. An invalid explicit path disables discovery. To switch off, remove the entries.

Hook format checked on 2026-12-24: [Claude Code hooks](https://code.claude.com/docs/en/hooks).
