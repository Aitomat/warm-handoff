---
name: warm-handoff
description: Handoff, Welle (work wave), Zwischenrufe (interjections) and safe resume. Use at session start, when the user says "Handoff", "Welle", "Zwischenrufe", "weiter", "Sessionstart", hands over a saved handoff (.md/.rtf), or before a pause; preserves user input verbatim, executes explicitly authorized work waves with file ownership and provider-neutral evidence, and writes the next handoff.
---

# Warm Handoff

## Every turn

1. **Stamp.** The first reply to every new user message starts with `Name, DD.MM.YYYY-HH:MM` from `date "+%d.%m.%Y-%H:%M"`.
2. **Interjections loop.** With an active interjections file, on every message and wake-up:
   - `scripts/zwischenrufe.sh lesen FILE` (read) before you act or report.
   - `scripts/zwischenrufe.sh antworten FILE ANSWER.md [--offen OPEN.md]`. On exit 3 resolve the cause, reread, update and retry.
   - List unanswered questions below the field. After each RTF reply, `kompakt` keeps the latest three (HF-07).
   - `scripts/zwischenrufe.sh pruefen FILE` (check). The turn ends only on exit 0.

   Only the script writes markers and replies.
3. **Saved state counts.** Cmd-S releases input within the existing authorization. Leave the user's open documents alone; only `antworten` saves and closes exactly the interjections file, so typed text survives. Saving wakes nothing: no file watchers.
4. **Lose nothing.** Never overwrite an answered handoff; archive with `mv` instead of `rm`.
5. **Head of every document:** line 1 its own absolute path, line 2 the as-of time from `date`.
6. **A handoff records intent** and grants no permission.

<!-- rule:WH-01 -->
## 1. Establish scope

Read `AGENTS.md`, then the latest saved handoff and all later messages as one ordered input stream. Record authorized scope, prohibitions, file ownership and required evidence. Load exactly one adapter: [Codex](references/codex.md) or [Claude Code](references/claude-code.md).

<!-- rule:WH-02 -->
## 2. Resume without loss

Read the saved source in full, first line to last, unfiltered. User text stays verbatim; interpretation and answers stand apart. Verify completion claims against files, Git and tests; the rest is unknown.

<!-- rule:WH-03 -->
## 3. Run a wave

Before planning or starting, read [wave execution](references/wave-execution.md); for model choice, [model routing](references/model-routing.md). Always:

- Answer the user's questions at once, in the chat and in the interjections file.
- **Bundle new wishes (WV-13).** Collect small ones; from 3–5 items one agent takes them together as soon as a slot is free, repeatedly within a wave. Separate agents only for large topics. Near the end of a wave, and for very large wishes: the collection file for the next wave. At once and alone only if the user cannot continue working, data loss threatens, or they say "now" ("sofort").
- Every worker has exclusive paths and acceptance criteria; one build at a time.
- After three failures at the same obstacle, stop and report with evidence (WV-17).

<!-- rule:WH-04 -->
## 4. Documents

- **One inbox:** the handoff footer until wave start, then one editable interjections RTF per wave (HF-07). Create it with `scripts/zwischenrufe.sh neu <project root>/_zwischenrufe-<PROJECT>-<date>-<wave>.rtf "Title"`. (Capitals.)
- **Writing a handoff:** first read [handoff format](references/handoff-format.md) in full. The file is created directly in the archive folder and stays there.
- **Visual tests:** test yourself, then show marked pictures or a film ([visual review](references/visual-review.md)).
- **Handoff RTF:** only with `scripts/handoff-rtf.sh`; read [RTF on macOS](references/rtf-macos.md) first.

<!-- rule:WH-05 -->
## 5. Optional helpers

Set up only with permission: [hooks](templates/hooks/README.md) that present unread interjections and remind about open ones, and [Context Mode](references/context-mode.md) for large output.

<!-- rule:WH-06 -->
## 6. Close

Reread the inbox. Check the empty gold field at the top of the RTF. Run required checks and confirm only owned paths changed. Then write the report: done, pending, running, each with evidence ([evidence scope](references/evidence-scope.md)) and the next step.

Clean wave (all workers done, blind review passed, full suite green): build, install, publish and write the handoff without asking, as far as authorized. Outstanding agent reports go under "Running and pending". On red tests, an unresolved finding or a blocked worker, name the gap and propose the next step.
