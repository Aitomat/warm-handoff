# Interjection hooks for Claude Code (optional)

<!-- rule:HK-01 -->
## What they do

- **`UserPromptSubmit`** puts the time and unread interjections into the context. The event also fires when a background agent reports or a scheduled task runs, so it covers every wake-up. Saving alone wakes nothing.
- **`Stop`** reminds at most once per file state when something read is unanswered or the inbox marker is missing. With `stop_hook_active` it exits silently, so it cannot loop.

<!-- rule:HK-02 -->
## Switch them on

Only the user switches them on; loading the skill never does.

1. Add the two entries from [`settings-hooks.json`](settings-hooks.json) to `~/.claude/settings.json` (all projects) or `.claude/settings.json` (one project). Keep existing entries under `UserPromptSubmit` and `Stop` and extend the lists. Adjust the path if the skill lives elsewhere.
2. `/hooks` shows whether both are loaded.
3. Start worker sessions in the same folder with `WARM_HANDOFF_HOOKS=aus` ("off"), or they are shown the interjections too.

The inbox is `ZWISCHENRUFE_DATEI`, otherwise the most recently modified `_zwischenrufe-*.rtf` or `_zwischenrufe-*.md` (RTF wins ties) in the project root. To switch off, remove the entries.

Hook format checked on 2026-12-24: [Claude Code hooks](https://code.claude.com/docs/en/hooks).
