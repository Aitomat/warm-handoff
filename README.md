# warm-handoff 🏄

**Primary language: English · [Complete German edition](README.de.md)**

Warm Handoff preserves user input and verified project state across pauses. It also defines safe, evidence-based work waves for Codex and Claude Code without treating either host as the core workflow.

The shared `AGENTS.md` points Codex and Claude Code to the workflow rules.

## Why it helps

**You stay creative while the agents work.** You do not have to sit beside a chat and wait. Write or dictate every idea, correction or question into one document and save it. The lead agent picks it up the next time it wakes, answers questions first, and adds late ideas to assignments that have not started. The handoff carries everything into the next session: what is verified, what is still running and what you need to decide.

## What changed?

The entry is shorter. Write in the handoff until the wave starts, then use one editable RTF. This reading view keeps open items at the top, the latest three replies with their originals below, and a wave journal at the bottom. Older exchanges move to the archive. Work starts on reading. Replies come in batches, with immediate attention to urgent items and chat questions.

**Small walkthrough study.** Astra and Sol each worked through ten scenarios we wrote, using the old and revised instructions. Each case scored 0–2 for correctness and 0–2 for clarity. Scores out of 40 were **Astra 26 → 40** and **Sol 22 → 37**. This small internal comparison assessed how the instructions were interpreted. It involved no live app runs.

## Watch instead of testing step by step

The agent runs the visual tests itself and hands over pictures with a number, a frame, an arrow and one sentence ("Look here: …"), joined into one film. You watch, pause and mention only what you notice; a time list beside the film tells the agent which test you mean. Colour, font and texts are adjustable. The scripts need macOS and `ffmpeg`. See [visual review](references/visual-review.md) and the [invented example](examples/visual-review/):

<img src="examples/visual-review/example-en.png" alt="Drawn sample window with a cut-off button, marked with number, sentence, frame and arrow" width="640">

```sh
scripts/review-video.sh examples/visual-review/list.json examples/visual-review/review.mp4
```

## Adaptive waves and blind acceptance

Before each start the lead checks available slots, file ownership and current load, memory and swap use. Only one build runs at a time.

Required reviewers begin with user expectations and a pinned candidate in a fresh context. They receive fixer reports only after their own first findings. Defects, false alarms and measurement gaps are tracked separately; a missing required review blocks a completion claim. See [WV-14 and WV-15](references/wave-execution.md).

## Long sessions

- **Compact instead of restarting.** One session can carry many waves. Before `/compact`, ask the agent what to type afterwards; it writes a continuation block into a file and hands you one sentence to paste.
- **Status reports** can be scheduled with permission. Saving never wakes an agent.
- **Blind cross-check:** a fresh reviewer, ideally another model, gets only the user's expectation and the pinned commit, never the fix explanation; every finding is proven with a red test before it is fixed.
- **Optional [Context Mode](references/context-mode.md)** keeps large logs and test output out of the conversation.

Details: [Claude Code adapter](references/claude-code.md) (CLA-05 to CLA-07), [wave execution](references/wave-execution.md) (WV-14 to WV-16).

## Milestones

- **October 2026:** one Claude Code main session ran for more than 50 hours (57 h measured from the session log) with five compactions instead of restarts. Within it, the largest wave so far: 57 packets with 60 agents in 5.5 hours, followed by a blind second-model review whose 24 findings were each proven with a red test and fixed before the full suite ran green.

<!-- section:SURFACES -->
## Choose a surface

| Need | English | German | Installable entry |
|---|---|---|---|
| Routine, low-context use | [Compact skill](SKILL.md) | [Installable compact German skill](variants/compact-de/SKILL.md) | package `compact-en` or `compact-de` |
| Adoption, training, audit | [Full skill](variants/full/SKILL.md) | [Installable full German skill](variants/full-de/SKILL.md) | package `full-en` or `full-de` |
| Codex host behavior | [Codex adapter](references/codex.md) | [Codex adapter](references/codex.de.md) | load on demand |
| Claude Code behavior | [Claude adapter](references/claude-code.md) | [Claude adapter](references/claude-code.de.md) | load on demand |

All unqualified active files are English. Every active instruction has a `.de.md` semantic counterpart listed in [the machine-readable language matrix](docs/language-matrix.json). Spanish is deferred. Audio, video, and website material remain future proposals.

<!-- section:INSTALLATION -->
## Install one variant

Inspect an existing destination first and preserve it separately. Do not merge files into an occupied skill directory.

Choose exactly one package from `docs/language-matrix.json`. Copy its `entry` into a new destination as `SKILL.md`, then copy only its listed `resources`, preserving their relative paths. Typical destination parents are `~/.codex/skills/` for Codex and `~/.claude/skills/` for Claude Code. The four package IDs are `compact-en`, `compact-de`, `full-en`, and `full-de`; every installed package has a unique skill name.

| Package | Entry copied as `SKILL.md` | Skill name | Codex invocation | Claude Code invocation |
|---|---|---|---|---|
| `compact-en` | `SKILL.md` | `warm-handoff` | `$warm-handoff` | `/warm-handoff` |
| `compact-de` | `variants/compact-de/SKILL.md` | `warm-handoff-de` | `$warm-handoff-de` | `/warm-handoff-de` |
| `full-en` | `variants/full/SKILL.md` | `warm-handoff-full` | `$warm-handoff-full` | `/warm-handoff-full` |
| `full-de` | `variants/full-de/SKILL.md` | `warm-handoff-full-de` | `$warm-handoff-full-de` | `/warm-handoff-full-de` |

Do not copy the whole repository. Historical evidence, personal helpers, review artifacts, tests, and files such as `docs/.sol-err`, `scripts/codex-limit.sh`, or `scripts/skills-uebersicht.sh` are not part of an active package. The package manifest includes only the selected entry, its revision-local references, the renderer, validation, and reply scripts, and the matching project-agreement template. No global settings or project instruction files are changed by installation.

RTF requires macOS, Bash, Python 3.9 or later and `textutil`. Interjections also use TextEdit.

Generate requested handoff RTFs exclusively with `scripts/handoff-rtf.sh`, using absolute source/output paths and a new output filename. Text behind `>>>` stays black on gold at 18 pt. See [RTF safety](references/rtf-macos.md) for control words, answer boundaries, and verification limits.

Each wave has **one editable RTF** for interjections and replies. Dictate into the empty gold `>>> ` at the top and save with Cmd-S. Your exact words and the reply appear below, newest first. Edits to older passages are picked up too.

Use [`scripts/zwischenrufe.sh`](scripts/zwischenrufe.sh) with `neu FILE.rtf "Title" --lang en`, `lesen` (read), `zeigen` (preview), `antworten` (reply) and `pruefen` (check). For legacy Markdown use `umstellen OLD.md NEW.rtf [TITLE]` to migrate it. The original stays intact. On exit 3 resolve the cause and read again. See HF-07 in [handoff format](references/handoff-format.md). Optional for Claude Code: [two hooks](templates/hooks/README.md) that preview unread input and remind without blocking. Set `ZWISCHENRUFE_DATEI` to select the RTF. Otherwise the hook lists ambiguous matches within 48 hours of the newest save.

Cmd-S releases saved input within existing authorization. New handoffs are created directly in `<project>/handoff-archiv/` and stay there; the interjections file lives in the project root. Run the tests below from the repository checkout; installed packages contain no tests.

```sh
scripts/handoff-rtf.sh /project/handoff-archiv/_handoff-DEMO-a.md /project/handoff-archiv/_handoff-DEMO-a.rtf --project-root /project
python3 -m unittest discover -s tests -v
```

<!-- section:CODEX-START -->
## Start with Codex

### Compact English (`compact-en`)

<!-- prompt:compact-en-codex -->
```text
$warm-handoff
Read the applicable AGENTS.md files and the complete saved handoff at <ABSOLUTE_HANDOFF_PATH>. Preserve user originals, verify current Git and test state, and continue only within the stated authorization. Use the Codex adapter and write the requested durable report before completion.
```

### Compact German (`compact-de`)

<!-- prompt:compact-de-codex -->
```text
$warm-handoff-de
Read the applicable AGENTS.md files and the complete saved handoff at <ABSOLUTE_HANDOFF_PATH>. Work in German, preserve user originals, and continue only within the stated authorization. Use the Codex adapter and write the requested durable report before completion.
```

### Full English (`full-en`)

<!-- prompt:full-en-codex -->
```text
$warm-handoff-full
Read the applicable AGENTS.md files and the complete saved handoff at <ABSOLUTE_HANDOFF_PATH>. Apply the full English workflow, preserve user originals, and continue only within the stated authorization. Use the Codex adapter and write the requested durable report before completion.
```

### Full German (`full-de`)

<!-- prompt:full-de-codex -->
```text
$warm-handoff-full-de
Read the applicable AGENTS.md files and the complete saved handoff at <ABSOLUTE_HANDOFF_PATH>. Apply the full German workflow, preserve user originals, and continue only within the stated authorization. Use the Codex adapter and write the requested durable report before completion.
```

<!-- section:CLAUDE-START -->
## Start with Claude Code

### Compact English (`compact-en`)

<!-- prompt:compact-en-claude -->
```text
/warm-handoff
Read the applicable AGENTS.md files and the complete saved handoff at <ABSOLUTE_HANDOFF_PATH>. Preserve user originals, verify current Git and test state, and continue only within the stated authorization. Use the Claude Code adapter and write the requested durable report before completion.
```

### Compact German (`compact-de`)

<!-- prompt:compact-de-claude -->
```text
/warm-handoff-de
Read the applicable AGENTS.md files and the complete saved handoff at <ABSOLUTE_HANDOFF_PATH>. Work in German, preserve user originals, and continue only within the stated authorization. Use the Claude Code adapter and write the requested durable report before completion.
```

### Full English (`full-en`)

<!-- prompt:full-en-claude -->
```text
/warm-handoff-full
Read the applicable AGENTS.md files and the complete saved handoff at <ABSOLUTE_HANDOFF_PATH>. Apply the full English workflow, preserve user originals, and continue only within the stated authorization. Use the Claude Code adapter and write the requested durable report before completion.
```

### Full German (`full-de`)

<!-- prompt:full-de-claude -->
```text
/warm-handoff-full-de
Read the applicable AGENTS.md files and the complete saved handoff at <ABSOLUTE_HANDOFF_PATH>. Apply the full German workflow, preserve user originals, and continue only within the stated authorization. Use the Claude Code adapter and write the requested durable report before completion.
```

<!-- section:REFERENCES -->
## Core references

- [Handoff format](references/handoff-format.md)
- [Authorized work waves](references/wave-execution.md)
- [RTF on macOS](references/rtf-macos.md)
- [Visual review: pictures and film](references/visual-review.md)
- [Optional Context Mode](references/context-mode.md)
- [Claude Code adapter](references/claude-code.md)
- [Model routing](references/model-routing.md)
- [Evidence scope](references/evidence-scope.md)

API specifications, effective host limits, and measured session values remain separate.

## Credits and license

Created by Yasin Akgün through day-to-day work on Aitomat. The handoff structure builds on [Matt Pocock's `/handoff`](https://www.aihero.dev/skills-handoff) and related public implementations. Contributions in English or German are welcome. See [LICENSE](LICENSE).
