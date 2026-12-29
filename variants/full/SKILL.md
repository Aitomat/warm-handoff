---
name: warm-handoff-full
description: Run the complete warm-handoff workflow for lossless resumptions, editable handoff documents, evidence-aware model routing, and authorized multi-agent work waves.
---

# Warm Handoff — complete workflow

This variant is for teaching and audits; `warm-handoff` is meant for routine rounds. The rule IDs are the same. Reference links are relative to the package root: install this file as `SKILL.md` together with the resources listed for `full-en` in `docs/language-matrix.json`.

## Every turn

1. **Stamp.** The first reply to every new user message starts with `Name, DD.MM.YYYY-HH:MM` from `date "+%d.%m.%Y-%H:%M"`. It shows the user that work has begun and lets them count requests.
2. **Interjections loop.** While an interjections file (Zwischenrufe) is active, on every message and every wake-up, including agent reports and timers:
   - `scripts/zwischenrufe.sh lesen FILE` (read) before you act or report. It shows everything new, including text further up, and remembers the state.
   - `scripts/zwischenrufe.sh antworten FILE ANSWER.md [--offen OPEN.md]`. Exit 3 means no reply was written, usually because something arrived since the read. Read again, extend the answer, retry.
   - Keep every user task, test and decision in “Offen von dir”, including everything pending in chat. State what, why, where (clickable link or exact menu path) and since when. Hand off only at session change or wave end. After each RTF reply, `kompakt` keeps the latest three (HF-07).
   - `scripts/zwischenrufe.sh pruefen FILE` (check). The turn ends only on exit 0.

   The script writes "AB HIER NEUE ZWISCHENRUFE" and the empty `>>>` line. Markers written by hand are the most common cause of lost interjections.
3. **Saved state counts.** Cmd-S releases input within the existing authorization. Leave the user's open documents alone; only `antworten` saves and closes exactly the interjections file, so typed text survives, and presents it to you as new. Saving wakes nothing: no file watchers.
4. **Lose nothing.** Never overwrite an answered handoff; archive with `mv` instead of `rm`.
5. **Head of every document:** line 1 its own absolute path, line 2 the as-of time from `date`.
6. **A handoff records intent** and grants no permission.

<!-- rule:WH-01 -->
## 1. Establish scope

1. Read the repository's `AGENTS.md`, the shared instruction file of all agents.
2. Identify the latest handoff, the inbox file it names and later user messages. Later instructions refine earlier ones without deleting their text.
3. Record goal, allowed and prohibited actions, owned paths, expected artifacts and check commands.
4. Inspect branch, working tree and affected files.

Ask only if required information cannot be derived or no independent work remains. Load exactly one adapter: [Codex](references/codex.md) or [Claude Code](references/claude-code.md).

<!-- rule:WH-02 -->
## 2. Resume without loss

Read every saved source in full, RTF on macOS through `textutil -convert txt -stdout`. User text stays verbatim; interpretation, decisions and answers go into their own sections.

Before acting, reconcile duplicates and late additions, separate decisions from proposals, verify named commits, files and test results, and mark anything unproven as unknown. Secrets do not belong in the next handoff.

<!-- rule:WH-03 -->
## 3. Run a wave

Before planning or starting, read [wave execution](references/wave-execution.md); for model choice, [model routing](references/model-routing.md). The sequence:

1. Save the plan: goal, exclusive paths, dependencies, acceptance and wave number (WV-01).
2. Preflight and smoke test (WV-06 to WV-09).
3. Longest topics first, one worker per start after a fresh measurement, one build at a time (WV-04, WV-10, WV-14).
4. During the wave, answer the user's questions at once, in the chat and in the interjections file. **Bundle new wishes (WV-13):** collect small ones; from 3–5 items one agent takes them together as soon as a slot is free, repeatedly within a wave. Separate agents only for large topics. Near the end of a wave, and for very large wishes: the collection file for the next wave. At once and alone only if the user cannot continue working, data loss threatens, or they say "now" ("sofort").
5. After three failures at the same obstacle, stop and report with evidence (WV-17).
6. Merge early, have it reviewed blind, then run the full suite (WV-11, WV-15).

<!-- rule:WH-04 -->
## 4. Documents

- **One inbox:** the handoff footer until wave start, then one editable interjections RTF per wave (HF-07). Create it with `scripts/zwischenrufe.sh neu <project root>/_zwischenrufe-<PROJECT>-<date>-<wave>.rtf "Title"`. Two parallel inboxes lose answers. (Capitals.)
- **Writing a handoff:** first read [handoff format](references/handoff-format.md) in full; it holds the 17-part section order. The file is created directly in the archive folder and stays there, so linked paths hold.
- **Visual tests:** test yourself, then show marked pictures or a film ([visual review](references/visual-review.md)).
- **Handoff RTF:** Markdown is the source, the RTF is the user's answer document. Create it only with `scripts/handoff-rtf.sh`; read [RTF on macOS](references/rtf-macos.md) first. Renderer checks, typing in TextEdit and pasting into other apps are three separate proofs.

<!-- rule:WH-05 -->
## 5. Optional helpers

Set up only with permission: [hooks](templates/hooks/README.md) that present unread interjections on every wake-up and remind once at the end of a turn about open ones, and [Context Mode](references/context-mode.md) for large output. Compaction, wake-ups and status line are described in the [Claude Code adapter](references/claude-code.md).

<!-- rule:WH-06 -->
## 6. Close

1. Reread the inbox and run `pruefen`. Check the fresh gold field at the top of the RTF.
2. Run the required checks and record exact results.
3. Confirm in Git that only owned paths changed.
4. Back every completion claim with an artifact or command ([evidence scope](references/evidence-scope.md)); manual checks not performed stay open.
5. Write the report: done, pending, running, blocked, next entry point.

Clean wave (all workers done, blind review passed, full suite green): build, install, publish and write the handoff without asking, as far as authorized. Outstanding agent reports go under "Running and pending". On red tests, an unresolved finding or a blocked worker, name the gap and propose the next step.
