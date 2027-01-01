# Handoff Format

<!-- rule:HF-01 -->
## One inbox
Use a new dated revision. Preserve answered files. For unsaved input state the gap and ask for a save. Only the handoff footer accepts input until wave start, then only the RTF in HF-07. Point the other location to it.

<!-- rule:HF-02 -->
## Content of the core sections

- **Objective and authorization:** outcome, allowed and prohibited actions, file ownership.
- **Verified state:** branch/HEAD, changed files, passed checks, evidence paths.
- **Running and pending:** started work, dependencies, unknowns, real blockers, open older wishes with source, pointer to the collection file (WV-13).
- **Decisions and questions:** only what the user must decide; under each question `>>>User answer:` and an empty gold paragraph.
- **Memory:** a few lasting rules, separate from the next steps.

<!-- rule:HF-03 -->
## Separate original and interpretation

Verbatim blocks sit between `<!-- user-original:start -->` and `<!-- user-original:end -->`, with spelling and order unchanged. Answers, decisions and summaries stay outside.

<!-- rule:HF-04 -->
## Evidence and location
Verify files, commits, status or tests yourself (EV-03). Specify outstanding manual steps.

Create Markdown and RTF directly in `<project>/handoff-archiv/` so links hold. Move older files there after incorporating answers only if authorized and the destination is free. Leave the root inbox for the user to clear.

<!-- rule:HF-05 -->
## Read the predecessor in full

Read this reference first. Then read the saved predecessor end to end (`textutil -convert txt -stdout FILE.rtf` on macOS). For long files record the path and contiguous line ranges through the last line. Filters and previews lose wishes. Reconcile each section separately. Put outstanding reports under “Running and pending” without waiting.

<!-- rule:HF-06 -->
## Mandatory section order

1. **Head with copy line** (HF-09)
2. Editing note
3. The state in three sentences
4. Objective and authorization
5. Verified state
6. Running and pending
7. User collection, verbatim, separated by source, new input only (HF-08)
8. What I made of it
9. Decisions and questions with `>>>User answer:`
10. Test list with `>>>User answer:` per item (HF-11), film on top (HF-12)
11. The through-line
12. Short roadmap
13. Measurement of the wave
14. Main documents and further documents
15. Memory (durable/session)
16. Logbook
17. `COLLECTION FOR THE NEXT HANDOFF`

Use level-two headings for sections 2–17 so HF-09 can check their order.

<!-- rule:HF-07 -->
## Interjections file

At wave start use `scripts/zwischenrufe.sh neu <project-root>/_zwischenrufe-<PROJECT>-<date>-<wave>.rtf "Title"` (uppercase project). Bind `ZWISCHENRUFE_DATEI` to this path for hooks. One writable RTF, newest first. Only the script writes markers and replies. It restores `AB HIER NEUE ZWISCHENRUFE` and an empty gold `>>> ` below path, time and title.

1. On each message, agent report or scheduled wake, run `lesen FILE.rtf` before acting. It remembers saved changes anywhere and flags a changed handoff. `zeigen` previews only. No polling, watchers or save hooks. Count each point once across reads. Start work per WV-13 without waiting for the reply.
2. Answer direct chat questions in chat now and record them in the next batch. Handle urgent items immediately. Otherwise collect 5–10 items or reply sooner at topic change or close. No empty acknowledgements. Reread before `antworten FILE.rtf ANSWER.md`. It saves and closes this file alone, quotes the original, replies above older exchanges and reopens it (RT-07).
3. After replies and before closing run `pruefen FILE.rtf`. Exit 0 confirms a ready field. During collection 5 means read and pending. New edits (4) wait for the next regular read, or reread now if closing. Check missing marker or field (6). At close answer the remainder and require 0.

**Open items.** Ask new questions at the bottom of the reply with context. Wait for the next user input, even on another channel. Timers, repeated reads and worker reports do not count. Reconcile saved fields, history, handoff and chat. At the next batch put only unanswered questions and outstanding user tasks, tests and decisions under “Offen von dir”. Check meaning and timing. Carry unresolved questions into the handoff even if there is no further input. The script can catch an identical new question line ending in `?` submitted in both places. Give what, why, clickable link or exact menu path, and since when.

- `--offen OPEN.md` replaces the list. One item per line, continuations indented by at least two spaces, `## ` for groups. Omit to keep pending items. Filled fields move into the quote with the item. Empty groups disappear.
- Close chat answers with `--erledigt "unique Markdown prefix"` per item. To reword, also add the replacement. Missing pending entries (even in an empty list) or reintroduced closed first lines stop saving with exit 3. Give distinct new issues distinct first lines.

**Wave journal.** The empty footer defaults to German. For “So far in this wave” add `--lang en` after the title at creation. Use `--tagebuch NOTES.md` with replies or `tagebuch FILE.rtf NOTES.md` separately when saved and clear. One line per topic, e.g. `search | in progress | Search | Test pending`. Status is `in progress`, `done` or `decided`. Reusing a key updates and moves it to the top with current time. Deleted keys stay blocked in `format.json` this wave. Treat annotations as interjections.

**Reading view and archive.** The active RTF doubles as the reading view. Each reply automatically runs `kompakt FILE.rtf [--behalte N]`. Keep header, input, open list, journal and latest three replies including originals. Replies without user text count. Older content including damaged or unpaired text moves verbatim in order to the top of `zwischenrufe-archiv/FILE-archiv.rtf`. Zero moves all history.

`kuerzen FILE.rtf [--behalte N] [--sofort]` moves complete pairs only. Both back up the inbox and reread the archive before replacing it. Both honor `WARM_HANDOFF_ARCHIVE_MINUTES` (default 0, bypass with `--sofort` on `kuerzen`). Unsaved or pending input stops shortening (3).

On exit 3 resolve the cause (editor, attachment, list or new input), reread, revise and retry. If shortening failed after publication, check the saved reply before retrying to avoid duplicates.

Migrate saved legacy Markdown (`Neue Zwischenrufe gelesen: ja/nein`) once with `umstellen OLD.md NEW.rtf [TITLE]`. Keep the original. If the target exists, preserve both originals and check for a complete transfer. Create a new revision for gaps. Continue only in the verified RTF.

<!-- rule:HF-08 -->
## New input only
Collect new footer, interjection and chat text verbatim. Check chat and interjections including archives separately from the HF-09 footer check. Map predecessor answers only under “What I made of it”, one line per answer such as `F2 → shortened (source: filename, F2)`.

After HF-05 use `Older originals: <absolute predecessor path>, section "<name>"`. List older open wishes with time and source under “Running and pending”. If the predecessor is missing, carry its originals forward verbatim again.

<!-- rule:HF-09 -->
## Revision ID, head and addenda

Head: line 1 the file's own absolute path, line 2 `Stand:` from `date`, then as one unbroken line without `>>>` `Ich habe das Handoff bearbeitet: <own .rtf path>`, then the title with project, date and revision ID. In the RTF, `handoff-rtf.sh` replaces line 1 with the RTF path.

- The revision ID is identical in file name, title, copy line and editing note. When copying a revision, replace every self-reference.
- Addenda go into the Markdown and become a new revision. Never change the RTF directly.
- Before rendering run `scripts/handoff-pruefen.py NEW.md` and `scripts/sammlung-pruefen.sh NEW.md PREVIOUS.rtf`. Name the saved predecessor explicitly so a missing Markdown twin cannot skip the check. After rendering repeat the first command with `--rtf NEW.rtf` and run `scripts/sammlung-pruefen.sh NEW.rtf PREVIOUS.rtf`. Check all 17 sections in the output too.

<!-- rule:HF-10 -->
## Archive
Keep RTFs and verbatim input permanently. Only the user may remove Markdown sources. Never use `rm` on handoffs.

<!-- rule:HF-11 -->
## Test list as pre-acceptance A/B/C

A checking agent pre-sorts the tests; the questions stay unchanged in the handoff.

- **A, only you:** needs real hardware or real experience. Mandatory tests first, `>>>User answer:` per test.
- **B, a picture is enough:** rendered pictures in a local gallery, one sentence "what to look for" per picture, one shared answer field "deviations only".
- **C, proven:** named test or checked picture; no action.

When in doubt, A. The number per group and the estimated time go on top. Checking tools add nothing to the subject; missing parts are a finding. The user's real app stays free of computer control. The pre-acceptance is a companion document with its own RTF twin.

<!-- rule:HF-12 -->
## Film for the visual tests

From about four tests in group B, one film of the marked pictures stands at the top of the test list: absolute path, length, picture folder, then the shared answer field "deviations only". Every number in the film exists in the test list, with its evidence (operated or rendered). Without an answer a test stays unconfirmed. Creation and privacy check: [visual review](visual-review.md).

See [wave execution](wave-execution.md), [evidence scope](evidence-scope.md) and [RTF on macOS](rtf-macos.md).
