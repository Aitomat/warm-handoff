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

The lead makes decisions, handles quick steps and verifies results. Delegate substantial work once when authorized. Queue it when slots are full. Use direct workers unless a topic needs coordination. Keep `A · topic · model/effort` in plan and report.

In guardian mode delegate research, implementation, QA, visual checks, reports and handoff. Accept in batches. Rely on completion messages, requesting status only when needed.

A report names changed paths, tests, evidence, limits and open dependencies. Integration reviews the diff and repeats the smallest meaningful check; a completion message alone proves nothing.

<!-- rule:WV-04 -->
## Build lock
Serialize builds through a lock in the project test script unless the project sets other limits. A paused build still consumes memory. Wait quietly in the foreground without a second attempt. Only clear authorized locks with proven dead owners. End your own waits and helper processes before reporting.

Each owner builds the integrated topic once at the end. Workers only check syntax. Count a build once tests start. Retry earlier aborts under WV-17 and rebuild after further changes. Report all runs.

<!-- rule:WV-05 -->
## Communication

The inbox follows HF-07 in [handoff format](handoff-format.md). Report to the user: decisions, real blockers, material risks, evidenced results. Their instructions take precedence over general delegation advice.

<!-- rule:WV-06 -->
## Permissions build agents need

Settle before the start and write into every brief:

1. **Write access to tool caches** outside the working folder, such as `~/.cache` (Codex: `--add-dir`).
2. If a permission is missing, identify the affected check and use the host's approval process.
3. Make intermediate commits only if authorized and with explicit file lists.
4. **Lifetime:** does the worker survive an abort of the main session?

<!-- rule:WV-07 -->
## The machine belongs to the user

Choose parallelism to suit the machine. Measure load before and after the wave. If the machine slows down, defer further starts and lower the priority of your own processes when authorized.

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

- Respect project limits and the shared build lock (WV-04). Check memory pressure, load and the trend in swap usage.
- Defer starts if required measurements are missing. Elapsed time alone never authorizes a start.
- Measure at natural checkpoints. Loading the skill sets up neither monitoring nor wake-ups.

<!-- rule:WV-13 -->
## Start work independently of replies
At each read classify wishes immediately. HF-07 sets the reply rhythm. Answer chat questions now and investigate further as needed.

- Work blocked, data at risk or “now” takes priority. Handle individually at once.
- For unstarted work append the dated verbatim line to its brief. Leave running briefs unchanged and treat additions separately.
- While time remains, send 3–5 small items (about ten minutes each, around five in large waves) across topics to one available worker per WV-14. Repeat while long tasks run. Give large early topics their own worker.
- Collect very large or late wishes beside project plans, with verbatim source line and time. The lead switches when workers are nearly done or final build starts. Link the collection under “Running and pending” and carry every item into the next plan.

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
## Close
Verify all workers finished, WV-15 passed and the full suite exited green on the integrated revision. Then as authorized build without asking, self-test the finished artifact, check its exit status directly, install and publish. Red tests, unresolved findings or blocked workers stop release. Ask with the gap and a proposal.

At wave end write the handoff without waiting for outstanding reports. Include their status. If WV-20 applies, issue only the final update as a new revision.

<!-- rule:WV-20 -->
## Overlapping waves

When all topics are merged and only full suite, visual check and package are missing:

1. At the handover write all questions and list pending checks including the running suite. Follow up after packaging (WV-12).
2. Start the next wave with the topics that need no answer from the user, fed from the collection file (WV-13). Create one editable interjections RTF at wave start (HF-07). First close the previous inbox under HF-07.
3. Until the package is done, neither build nor merge in the merge folder; the new wave works in its own worktrees.

Clean up work folders and test copies only with authorization and after checking for pending changes.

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
## Verify publication

Follow the project's authorization and branch rules. Check the target branch and published revision in each affected repository. Report local changes separately from published changes. Keep untested or private work local.

See [Codex](codex.md), [Claude Code](claude-code.md), [model routing](model-routing.md) and [evidence scope](evidence-scope.md).
