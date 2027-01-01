# Handoff Format

<!-- rule:HF-01 -->
## New revision, clear inbox

Every handoff is a new dated file; an answered source stays unchanged. Only the saved state counts. Name unsaved input as a gap and ask the user to save.

There is exactly one active inbox: the collection footer of the handoff until wave start, then the interjections file. The other place only points to it.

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
## Done needs evidence; storage in the archive

Done is what an artifact, commit, status or test proves. "Started", "file exists" and agent messages are not enough. Name open manual checks with their exact step.

Markdown and RTF are created in `<project>/handoff-archiv/` from the start and stay there, so linked paths hold. If an older answered handoff still sits elsewhere, move it there with `mv` once its answers are taken over. The interjections file lives in the project root; the user clears it away.

<!-- rule:HF-05 -->
## Read the predecessor in full

Before writing, read the predecessor from first line to last, large files in blocks. Truncating, filtering or only searching for `>>>User answer:` makes whole sections disappear. Do not wait for further agent reports: they go under "Running and pending".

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

The handoff is finished when all 17 are present; check against the file before rendering.

<!-- rule:HF-07 -->
## Interjections file

Each wave has one writable RTF in the project root. The user reads and writes in that file. `scripts/zwischenrufe.sh` supplies markers and replies. Directly below the path, time and title come `AB HIER NEUE ZWISCHENRUFE` and an empty gold `>>> `. Each reply restores a fresh field there.

| When | Command | Effect |
| --- | --- | --- |
| Wave start | `neu FILE.rtf "Title"` | Create and open in the background |
| Each message and wake-up | `lesen FILE.rtf` | Show edits anywhere with one line of context, remember the state and flag a changed handoff |
| Preview | `zeigen FILE.rtf` | Read without recording the state |
| After working through it | `antworten FILE.rtf ANSWER.md` | Save and verify, retain edits in place, reply at the top and reopen (RT-07) |
| Before turn end | `pruefen FILE.rtf` | Only exit 0 means everything is read and answered and the field is ready |

Keep everything the user still needs to do, test or decide in “Offen von dir” directly below the input field. Include every pending item mentioned in chat. State what, why, where (clickable link or exact menu path) and since when so each item makes sense hours later without chat. Verbatim interjections follow, newest first, each with its reply. A handoff is needed only when sessions change or a wave ends.

`antworten FILE.rtf ANSWER.md --offen OPEN.md` updates the list. Start each item on a new line and indent continuations by at least two spaces. Use `## ` for subheadings. Omitting `--offen` keeps pending items. Run `lesen` before replying. Filled answers move into the quote with the entire item. Empty groups disappear.

Omitting an unanswered first line stops the script before saving with exit 3. To remove an item, pass `--erledigt "unique prefix of the first Markdown line"` once per item. To reword it, also add the new item to `--offen`. The same safeguard applies to an empty list.

Each new RTF starts with an empty diary at the bottom. For “So far in this wave”, add `--lang en` after the title with `neu` (default German). Update with `antworten FILE.rtf ANSWER.md --tagebuch NOTES.md` or separately with `tagebuch FILE.rtf NOTES.md`.

Write one line per topic, e.g. `search | in progress | Search | Test pending`. Use `in progress`, `done` or `decided`. Reusing a key replaces the entry and moves it to the top with the current time. Deleted keys stay blocked in `format.json` for the wave. Read and answer annotations as interjections. Unsaved or pending input blocks standalone `tagebuch`. Both archive commands leave the diary in place.

`kompakt FILE.rtf [--behalte N]` runs after each RTF reply. It keeps the header, input field, “Offen von dir” and the newest N replies (default 3) with their user text. Replies without user text count too. Everything below moves verbatim, in order, to the top of `zwischenrufe-archiv/FILE-archiv.rtf`, including broken separators and unpaired text. Use `--behalte 0` for the whole history.

`kuerzen FILE.rtf [--behalte N] [--sofort]` moves only complete pairs. Both commands honor `WARM_HANDOFF_ARCHIVE_MINUTES` (default 0, `--sofort` skips the wait), back up the inbox and reread the archive before replacing the inbox. Unsaved, unread or unanswered input blocks shortening (exit 3).

Exit 3 means no new reply. Resolve editor or attachment issues, reread, update the answer and retry. Exit 4 means unread, 5 read but unanswered, 6 missing marker.

Ongoing `.md` files retain their existing flow with an appended answer, `Neue Zwischenrufe gelesen: ja/nein` and end marker. To migrate, save first and run `umstellen OLD.md NEW.rtf [TITLE]`. The original stays untouched. The RTF contains the previous blocks verbatim, newest first. Continue only there.

- Answer short items at once, sort the rest per WV-13 and say so in the reply.
- Saving is not a request: no file watchers, no save hooks. Reading happens on every wake-up that takes place anyway.

<!-- rule:HF-08 -->
## Only new input verbatim

The collection holds verbatim what the user has entered since the predecessor: its collection footer, the interjections file and the wave's chat messages. Answers from the predecessor's answer fields appear only under "What I made of it", one line per item:

`F2 → skill shortened (source: _handoff-<project>-<date>-CL, F2)`

One line replaces older originals: `Older originals: <absolute path of the predecessor>, section "<name>"`. Three conditions keep this lossless:

1. Every older wish still open is listed with source and time under "Running and pending".
2. The predecessor is still read in full (HF-05).
3. If the predecessor cannot be found, its originals are carried over verbatim once more.

`scripts/sammlung-pruefen.sh` checks this against the direct predecessor.

<!-- rule:HF-09 -->
## Revision ID, head and addenda

Head: line 1 the file's own absolute path, line 2 `Stand:` from `date`, then as one unbroken line without `>>>` `Ich habe das Handoff bearbeitet: <own .rtf path>`, then the title with project, date and revision ID. In the RTF, `handoff-rtf.sh` replaces line 1 with the RTF path.

- The revision ID is identical in file name, title, copy line and editing note. When copying a revision, replace every self-reference.
- Addenda go into the Markdown and become a new revision. Never change the RTF directly.
- Before and after rendering run `scripts/handoff-pruefen.py <handoff.md>`, plus `scripts/sammlung-pruefen.sh` with the answered predecessor as saved RTF.

**Stamp:** the first reply to every new user message, interjections included, starts with `Name, DD.MM.YYYY-HH:MM` from `date`; interim messages of the same chain carry none. The user counts requests by it.

<!-- rule:HF-10 -->
## Archive

RTF handoffs stay in the archive for good. The user may delete Markdown sources; the agent deletes no handoff. The verbatim collection remains alongside the interpretation.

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
