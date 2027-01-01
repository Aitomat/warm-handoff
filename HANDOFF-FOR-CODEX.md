# HANDOFF FOR CODEX — the checklist to work through

Whoever writes a handoff — Codex, Claude, or a guardian — works through this page
top to bottom. It is a short form, not a replacement: the binding texts are
[SKILL.md](SKILL.md), [handoff format](references/handoff-format.md),
[RTF on macOS](references/rtf-macos.md) and
[wave execution](references/wave-execution.md).
German edition: [HANDOFF-FÜR-CODEX.md](HANDOFF-FÜR-CODEX.md).

## 0. Hard rules — tick every box

A Codex lead has skipped exactly these before. The checklist is in the
[Codex adapter](references/codex.md) (rule CDX-05); in short:

- [ ] Timestamps from `date`, never estimated.
- [ ] First line = absolute path of the document, second line = as-of time.
- [ ] New handoff directly in the archive folder; never moved, never overwriting an answered one.
- [ ] One inbox: handoff footer until wave start, then one editable interjections RTF per wave.
- [ ] Open [handoff format](references/handoff-format.md) in full first.
- [ ] Read the predecessor unfiltered, first line to last.
- [ ] Check authorization for closing and publishing under WV-12 and WV-21.

## 1. Read everything first — never guess the source

- The **named** predecessor handoff, not the one with the newest timestamp.
- The RTF answers: `textutil -convert txt -stdout FILE.rtf`.
- The Zwischenrufe (interjections) file and the chat steering messages.
- **Only the saved state counts. Cmd-S is the user's release within existing authorization.** Text left
  unsaved in an editor has not been read: ask for the save, or mark the gap
  explicitly as a gap. Never save, close, or recreate the user's answer file in
  order to read it.
- `[Pasted text]` / `Pasted Content` is **not content**. Open the referenced
  file; if it is missing, leave that input explicitly open.
- Preserve user originals verbatim; put interpretation and replies in separate
  sections.
- **Read it unfiltered (2026-09-14).** Read the predecessor handoff from the
  first line to the last. Never truncate long lines, never grep only for
  `>>>Userantwort:`, never filter "to save tokens" — that is exactly how the
  through line, roadmap, measurement, main documents, memory, and logbook once
  vanished from the successor revision. Read oversized files in blocks, but
  completely.
- **Open the reference** before writing: `references/handoff-format.md` in the
  skill repo (rules HF-05 and HF-06). "I know the format" does not count.

## 2. Structure and interjections

Check all 17 sections against HF-06 in [handoff format](references/handoff-format.md). Reconcile new input from the footer, inbox, archive and chat item by item. Link older open requests and list outstanding reports under “Running and pending”.

Use [zwischenrufe.sh](scripts/zwischenrufe.sh) per HF-07. Before switching, verify that all replies are saved and `pruefen` exits with 0. Carry unanswered questions into the handoff even without further input.

## 3. The four scripts

Always use them; never rebuild them by hand.

| Script | Purpose | Call |
| --- | --- | --- |
| [`handoff-rtf.sh`](scripts/handoff-rtf.sh) | Markdown → RTF twin: clickable link fields, 18 pt, gold answer paragraphs | `scripts/handoff-rtf.sh docs/handoff-new.md /project/handoff-new.rtf --project-root /project` |
| [`handoff-inputs.py`](scripts/handoff-inputs.py) | Snapshot of the saved sources with hash and timestamp before reading and writing | `python3 scripts/handoff-inputs.py …` |
| [`handoff-pruefen.py`](scripts/handoff-pruefen.py) | **Required before and after rendering:** path and as-of lines, revision ID in the title, copy line, self-references in the header, HF-06 section order; with an RTF twin also its header | `python3 scripts/handoff-pruefen.py docs/handoff-new.md` |
| [`sammlung-pruefen.sh`](scripts/sammlung-pruefen.sh) | **Before and after rendering** requires the immediate predecessor's final collection footer verbatim, checks the reference to its answer fields, and reports answers repeated verbatim (HF-08) | `scripts/sammlung-pruefen.sh NEW.md PREV.rtf` and `scripts/sammlung-pruefen.sh NEW.rtf PREV.rtf` — pass answered predecessors as the saved RTF |

`sammlung-pruefen.sh` is a heuristic, not a completeness proof. Reconcile answers
outside recognized sections point by point as well.

## 4. The RTF twin

The Markdown is the agent source; the **RTF is the file the user answers in**.
Full detail in [RTF on macOS](references/rtf-macos.md).

- Always produce handoff RTFs through `scripts/handoff-rtf.sh`. Direct `textutil` is for
  reading and checking only, never for generating.
- The renderer **refuses any existing target**, symlinks included. A new version
  gets a new file name; the answered file stays untouched.
- Pass `--project-root` when the project root is known.
- Use `[Label](<docs/Open questions.md>)`, backticks or `⟦Screenshot: /absolute/path with spaces.png⟧` for paths containing spaces.
- Behind `>>>`, pasted and typed text stays black on gold at 18 pt, including continuation and the document default. Agent text resets the background; exact control words and evidence scopes are in RT-03/RT-03b of the RTF reference linked above.
- **Archive answered handoffs in `handoff-archiv/`** of the same project
  (HF-04, HF-10).
- After generating, `grep -c "file://" FILE.rtf` must be > 0 as soon as the
  document contains local references.
- Roundtrip and hyperlink verification run automatically. They do **not** prove
  readability, link clicks, or paste behavior in another application — keep those
  three evidence scopes apart and name what stays open.
- Regressions: `TMPDIR=/tmp python3 -m unittest discover -s tests -v`.

## 5. Before handing over

- `handoff-pruefen.py` and `sammlung-pruefen.sh` have run and are clean.
- All sources rechecked for late additions; originals reconciled point by point.
- Local links checked; real commit/push evidence in the report, no invented hashes.
- Visual tests run by yourself, marked pictures in one folder, film and length on
  top of the test list, private content checked, rendered never called tested
  (HF-12, [visual review](references/visual-review.md)).
- Only owned paths changed.
- For wave work: own wait loops and background processes ended, expensive builds
  behind the shared project lock, one build per topic guardian at the very end.
  See [wave execution](references/wave-execution.md).
- Open remainders named explicitly instead of quietly counted as done.
