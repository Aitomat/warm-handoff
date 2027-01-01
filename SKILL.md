---
name: warm-handoff
description: Use at session start, Sessionstart, Handoff (.md/.rtf), Welle, Zwischenrufe, “weiter” or before pausing.
---

# Warm Handoff

## Every turn

If requested, stamp only the first reply per request or batch with `date "+%d.%m.%Y-%H:%M"`. Document lines 1–2 give absolute path and time from `date`.

Cmd-S saves input without granting rights or waking anyone. No polling. On each message or natural wake first run `scripts/zwischenrufe.sh lesen FILE` on the active RTF. Triage and start work. Immediately address blockers and answer chat questions and urgent items (stop, data loss risk, “now”).

Update the journal per topic. Batch replies at 5–10 items, topic change or close. Only `scripts/zwischenrufe.sh antworten FILE ANSWER.md` writes replies and markers. On exit 3 check saved state before retrying. `scripts/zwischenrufe.sh pruefen FILE` may return 5 while collecting. Close with 0 and an empty gold field.

Ask new questions at the bottom. Only after new user input reconcile channels and move open questions up to “Offen von dir” (HF-07). Without follow-up carry them into the handoff.

<!-- rule:WH-01 -->
## Start

Read `AGENTS.md` and one adapter ([Codex](references/codex.md) or [Claude](references/claude-code.md)). Record scope, bans, ownership and required evidence. Handoffs grant no rights.

<!-- rule:WH-02 -->
Read the latest saved handoff fully, then additions in order. Separate verbatim input from interpretation and answers. Check numbers at source. Report test results only after exit.

<!-- rule:WH-03 -->
## Wave

Before planning read [execution](references/wave-execution.md) and [routing](references/model-routing.md). The lead coordinates and verifies. If authorized, delegate substantial work and bundle 3–5 small tasks. Report repeated failures per WV-17.

<!-- rule:WH-04 -->
Use the handoff footer until wave start, then one editable RTF, newest first. At session change or wave end read [format](references/handoff-format.md) then predecessor fully, unfiltered. Archive each revision intact. Render [RTF](references/rtf-macos.md) only via `scripts/handoff-rtf.sh`. Check 17 sections before and after.

<!-- rule:WH-05 -->
Enable [hooks](templates/hooks/README.md) and [Context Mode](references/context-mode.md) only with permission.

<!-- rule:WH-06 -->
## Close

Reread inbox, verify ownership, run required checks and show your [visual tests](references/visual-review.md). Report done, pending and running with [evidence](references/evidence-scope.md) and next step. Release per WV-12.
