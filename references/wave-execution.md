# Authorized Work Waves

Order of a wave: plan (WV-01) → preflight (WV-09) → starts (WV-10, WV-14) → new wishes (WV-13) → acceptance (WV-15) → closing (WV-12, WV-20, WV-21). Limits set by the project take precedence.

<!-- rule:WV-01 -->
## Authorization and plan

A wave begins once the user has authorized objective and side effects and the plan is saved. Per packet: ID, outcome, exclusive paths, dependencies, acceptance criteria, model and effort, prohibitions, report path.

- Applicable user rules are part of the briefs; a lead never silently disables one. Name conflicts with host permissions explicitly.
- Wave numbers are one shared sequence per project across all hosts. Check numbers used in plans, reports and handoffs, and reserve the next free one in the plan. Continuations keep their number.

<!-- rule:WV-02 -->
## Capacity and ownership

Every writable path belongs to exactly one agent; whoever needs a foreign one stops and reports. Split by files and independently verifiable outcomes. Run builds, shared test state, services, integration and publication one after another. Never plan more parallelism than the host has.

<!-- rule:WV-03 -->
## Workers and guardians

Direct workers are the normal case. A guardian pays off when a topic needs its own coordination or integration. Agents carry the same name in plan and report: `A · topic · model/effort`.

If a project explicitly selects **guardian mode**, research, implementation, QA, visual inspection, reports and handoff run through guardians; the main session coordinates, decides and accepts in batches without duplicating detail work. Results arrive through automatic completion delivery; status questions only after 25 minutes, except for real blockers.

A result report names changed paths, tests, evidence, limits and open dependencies. Integration reviews the diff and repeats the smallest meaningful check; a completion message alone proves nothing.

<!-- rule:WV-04 -->
## One build at a time

Memory is the limit, not the number of agents.

- The lock lives in the project's test script, which every build must pass through; a sentence in the brief is not enough.
- Per topic, the owner builds once at the end over the integrated state. Sub-workers check syntax at most.
- A final build counts once it has reached the tests. Repeat earlier aborts within WV-17; build again after later changes. All runs go into the report.
- Wait for the lock in the foreground, without interim reports and without a second attempt alongside. End your own wait loops and background processes before the report.
- A paused build keeps its memory, so do not start the second one at all.

```sh
L=/tmp/<project>-build.lock
until mkdir "$L" 2>/dev/null; do
  P=$(cat "$L/pid" 2>/dev/null)
  if [ -n "$P" ] && ! kill -0 "$P" 2>/dev/null; then mv "$L" "<trash folder>/lock-$P-$$"; fi
  sleep 30
done
echo $$ > "$L/pid"; trap 'rm -f "$L/pid"; rmdir "$L"' EXIT
uptime; nice -n 10 <build and targeted tests>
```

Clear only locks whose process is proven dead.

<!-- rule:WV-05 -->
## Communication

The inbox follows HF-07 in [handoff format](handoff-format.md). Report to the user: decisions, real blockers, material risks, evidenced results. Their instructions take precedence over general delegation advice.

<!-- rule:WV-06 -->
## Permissions build agents need

Settle before the start and write into every brief:

1. **Write access to tool caches** outside the working folder, such as `~/.cache` (Codex: `--add-dir`).
2. **Nested sandbox:** on `sandbox_apply: Operation not permitted`, skip the tool's internal sandbox by option, never the host's. Such false starts do not count as builds.
3. **Intermediate commits** after every finished item, with an explicit file list.
4. **Lifetime:** does the worker survive an abort of the main session?

<!-- rule:WV-07 -->
## The machine belongs to the user

At most a quarter of the cores per build (`-j 3` on twelve) and `nice -n 10`. Measure load before and after the wave; above the core count it was too wide. If the machine becomes noticeably slow, lower running builds with `renice` instead of aborting them and start no new workers.

<!-- rule:WV-08 -->
## Smoke test

Before the wave, ONE worker with everyone's permissions performs the smallest real build and test run, in a folder nobody else uses. It must prove: writing to the tool cache, build and test, survival of a main-session abort. Repeat for a new host, model or permission set.

<!-- rule:WV-09 -->
## Preflight list

1. Prepare tool and compiler caches so that workers do not each install packages.
2. Set the toolchain environment explicitly.
3. Permissions per WV-06, smoke test per WV-08, launcher per WV-16.
4. Keep one versioned rules file for all briefs and extend it instead of copying it.

<!-- rule:WV-10 -->
## Choreography

- **Longest first.** The longest topics start first and get the build slot first. Each worker starts as soon as its own groundwork is ready.
- **Short chains:** at most four to five assignments in a row; prefer more chains side by side.
- **File boundaries in every brief** ("do NOT touch: …"). If two topics share a file, stack on the predecessor's branch.
- **Reuse built folders:** follow-ups run incrementally in the finished predecessor's folder once its leftover processes have ended.
- **Merge early, build late.** Finished work goes into the wave branch at once, with an explicit merge message including mandatory trailers. Never change sources in a folder that is being built.
- **If a build hangs** (0 % CPU, main thread asleep per `sample`), end your own helper process and continue. If a worker loops in the background, stop it and run its final test yourself.

<!-- rule:WV-14 -->
## One start after another

Host slots, write paths and the build slot are separate limits. Before EVERY start check ownership, dependencies and fresh machine readings, then start exactly one ready worker and measure again.

- Without a project limit: at most 5–6 agents, at most 4 of them building, starts about every 10 minutes. Agents without a build (research, concepts) fill gaps.
- Start only at normal memory pressure, at least 25 % reported free memory, one-minute load below the core count and no growing swap. Compare usage AND swap-out counters: three samples at least 30 seconds apart, none older than 120 seconds. These are trial values.
- If a reading is missing, defer the start. Elapsed time never grants it. Running workers stay.
- At night the budget may be higher with documented permission, under the same conditions.
- Measure at natural checkpoints. Loading the skill sets up neither monitoring nor wake-ups.

<!-- rule:WV-13 -->
## Bundle new wishes during the wave

The user keeps thinking while the agents work. Answer their **questions** first: what you know yourself, at once, in the chat and in the interjections file; a specialist agent delivers deeper answers later. Then sort every **wish**:

| Situation | What happens |
| --- | --- |
| User cannot continue working, data loss threatens, or they say "now" ("sofort") | at once and alone |
| Concerns an assignment not yet started | dated addendum with the verbatim source line in its brief |
| Small (around 10 minutes), wave runs on for a while | collect; from 3–5 items, next to a large wave from about 5, ONE agent takes them all together, across areas, as soon as a slot is free (WV-14) |
| Large topic, wave still at its beginning | its own agent |
| Very large, or the wave is ending | collection file for the next wave |

- **Bundling repeats.** Once enough items are there again, the next collecting agent starts. The wave grows; the package is built only when everyone is done.
- **Use waiting time.** If a large assignment still runs for long, say two hours, an agent completes the collected small items in that time.
- **Switch over.** When assignments are nearly done or the final build is running, everything new goes into the collection file. The lead picks the moment.
- Briefs of running workers stay unchanged; additions to them are new items.
- The **collection file** sits with the project's plans, each item with its verbatim source line and time. The handoff points to it under "Running and pending"; the next plan takes over every item.

<!-- rule:WV-11 -->
## Getting the first full suite green

- **Search for outdated contracts before the build.** Whoever changes visible texts, orders, dimensions or the number of built-in things searches the test tree for the old value, adds the hits to their filter and updates them to an equally strict contract. The lead repeats the search over all reports.
- Record tests changed outside the topic filter in the merge notes.
- A test that failed twice is a finding until flakiness is proven. Never install on a red full suite.
- Cross-check an agent's "not found" with a search of your own.
- For a crash or hang, read crash report and log first; the brief states the cause as proven, likely or suspected.

<!-- rule:WV-15 -->
## Blind acceptance

Acceptance cases are fixed before implementation, derived from expected behavior. The candidate is an immutable commit or hash.

- A **fresh reviewer** gets user expectations, synthetic cases, candidate and read tools. Worker conversation, fix description and other findings follow only after their own first finding. Behavior first, then code.
- **A finding counts with a red test** or a recorded reproduction; then the fix turns it green. The rest is a false alarm or an open measurement gap. Track all three separately and merge duplicates.
- The plan names the required reviewers, for difficult work also a second one from another model family. Both review the same candidate separately. If one is missing or they contradict each other, acceptance stays open; a majority does not replace a test.
- After a fix, pin the new candidate and repeat affected checks. A still image proves neither animation nor focus nor multiple screens.

<!-- rule:WV-12 -->
## Closing

All workers done, required reviews per WV-15 passed and full suite green: build, self-test, install, publish and write the handoff without asking, as far as authorized. On red tests, an unresolved finding or a blocked worker there is no package but a question with the gap and a proposal.

Run the self-test on the finished artifact, before installation, and take the exit code directly from the run.

<!-- rule:WV-20 -->
## Overlapping waves

When all topics are merged and only full suite, visual check and package are missing:

1. Write the handoff with all questions while the full suite runs; what is missing goes under "Running and pending". A short addendum follows after the package.
2. Start the next wave with the topics that need no answer from the user, fed from the collection file (WV-13). Create one editable interjections RTF at wave start (HF-07). Run `pruefen` on the active file before closing.
3. Until the package is done, neither build nor merge in the merge folder; the new wave works in its own worktrees.

Move work folders and test copies that are certainly finished to their machine's trash folder at once, using absolute paths for remote access.

<!-- rule:WV-16 -->
## Launchers

Before the wave, verify with a probe assignment that the agent really answered; the end of the waiting process does not prove it. Keep `set -u` and write `${NAME}` whenever a non-ASCII character follows: Bash 3.2 on macOS otherwise reads `$NAME“` as a different name.

<!-- rule:WV-17 -->
## Three failures at the same obstacle

After three failed runs of the same step, stop and report blocked: command, error, exit code, revision, hypotheses with their level of evidence, and the measurement that tells them apart. The lead decides further. Renamed commands or other parameters do not reset the count; waiting for a proven lock does not count. Required checks stay open.

<!-- rule:WV-18 -->
## Tempo

Measure duration from request to accepted change, separating lock wait, build, tests and rework, with source, sample size, cache state and failed attempts. Missing values are unknown; estimates are called estimates. Fix the largest proven bottleneck with the smallest complete change and compare the same task before and after. Once acceptance and required checks are green and no finding is open, stop checking.

<!-- rule:WV-19 -->
## Chains

Save follow-up assignments with their dependencies before the start. The chain starter lives independently of the coordinating agent; prove it with a probe assignment.

- **Loud stop:** a chain proven dead writes `⛔ Kette tot` with time, run, assignment, attempt, cause and next action to the wave log. Unknown state is called unknown.
- **Check successors:** if a predecessor has been accepted for over 15 minutes and no successor has started, examine report, process, dependencies and capacity. The deadline alone permits no restart.
- **Dry run:** every named folder, branch and access exists under the real permissions; if something is missing, the preflight fails without a silent substitute.
- **Complete brief:** absolute work, read, write and report paths, also in foreign repositories, tools, permissions, model and effort, prohibitions, acceptance. Name access needs, never credentials.

Status and evidence are bound to run, assignment and attempt.

<!-- rule:WV-21 -->
## Work that counts on GitHub

GitHub counts a commit on the profile only once it is on the repository's default branch and its author e-mail belongs to the account. Commits on work branches stay invisible until they are merged; then they appear on their original date.

- **After every tested intermediate state** and before every handoff, bring the work branches into the default branch and push, as far as authorized. Do not wait for the release at the end of the wave.
- **Check at the end of the day** and report the number: `git fetch`, then `git log origin/DEFAULT --since="YYYY-MM-DD 00:00" --oneline | wc -l` against the same count with `--all`. A large gap means finished work is stuck on branches.
- Cover every repository of the project, including website, plugin and skill.
- Untested or private work stays on its branch. Never split or invent commits to raise the number.

See [Codex](codex.md), [Claude Code](claude-code.md), [model routing](model-routing.md) and [evidence scope](evidence-scope.md).
