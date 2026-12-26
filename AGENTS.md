# Instructions for warm-handoff

This is the one shared instruction file for Codex, Claude Code and other agents. A `CLAUDE.md` is at most a pointer or symlink to it. User instructions and actual host permissions take precedence.

## Using the skill

Read `SKILL.md` in full; its six turn rules, its sections and the references they name are binding here. Codex loads `references/codex.md` and ticks every box of CDX-05. Rules live in exactly one place, by ID:

| Topic | Source |
| --- | --- |
| Stamp, interjections loop, saved state, document head | `SKILL.md`, "Every turn" |
| Interjections file, section order, verbatim input, archive, test list | `references/handoff-format.md` (HF) |
| Plan, builds, starts, bundling of new wishes, blind acceptance, closing | `references/wave-execution.md` (WV) |
| Models, effort, quota | `references/model-routing.md` (MR) |
| Marked pictures and review film | `references/visual-review.md` (VR) |
| RTF generation and opening documents | `references/rtf-macos.md` (RT) |

## Changing the skill

- Change a rule where it lives and refer to its ID elsewhere. Do not copy rule text into this file, the README or templates.
- English and German change together, with identical rule IDs and links. `SKILL.de.md` equals `variants/compact-de/SKILL.md`; `variants/full/SKILL.de.md` equals `variants/full-de/SKILL.md`.
- New package files go into `docs/language-matrix.json`. History and measurements go to `docs/`, never into `references/`.
- What agents keep forgetting becomes a script or check, not another sentence.
- The repository is public: no private names, paths or customer data.
- Run `TMPDIR=/tmp python3 -m unittest discover -s tests` before every commit. Tests use stand-ins for `osascript` and `open`.
