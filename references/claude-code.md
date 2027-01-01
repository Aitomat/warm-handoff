# Claude Code Adapter

<!-- rule:CLA-01 -->
## Host
Read current user instructions and shared `AGENTS.md`. Any existing `CLAUDE.md` is only a pointer or symlink. Use `/warm-handoff` where supported. Check version, workspace, tools and permissions. Hooks, agents, teams, worktrees and cache controls are version- and configuration-dependent.

<!-- rule:CLA-02 -->
## Agents and permissions

Use agents only inside the user's authorized scope. Assign exclusive files and explicit acceptance criteria. Agent completion messages are inputs to integration, not proof by themselves. Do not infer permission to push, install, open applications, or contact others from an old handoff or project template.

<!-- rule:CLA-03 -->
## Cache

Check context size and cache lifetime for each role on the selected host. Verify actual reuse separately (MR-02).

<!-- rule:CLA-04 -->
## Resume
Before switching models, compacting or ending a long run, save and verify the collection, assumptions and measurements. Write the handoff at a session boundary or wave end. After compaction reread `SKILL.md` and resume HF-07 on the same RTF, even without [hooks](../templates/hooks/README.md).

<!-- rule:CLA-05 -->
## Compact between steps
Keep the session. Before long pauses or `/compact` save state, running work, next step and files. Ask for a sentence to paste afterwards that reloads that file. Summaries can miss details.

<!-- rule:CLA-06 -->
## Status reports

Schedule reminders only with authorization. Loading and saving never schedule a wake. Reports may be delayed or missed. Use chat for urgent matters.

<!-- rule:CLA-07 -->
## Status line

Show observed session metrics and label missing data unknown. For long logs, read complete appended lines from the last byte offset and start over if the file shrinks.
