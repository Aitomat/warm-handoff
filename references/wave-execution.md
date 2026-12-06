/Users/pro16/Code/warm-handoff/references/wave-execution.md
Stand: 12.10.2026, 23:28

# Authorized Work Waves

<!-- rule:WV-01 -->
## Authorization and plan

A wave begins only after the user authorizes its objective and side effects. Persist a plan before starting workers. For every packet record: ID, outcome, exclusive paths, dependencies, acceptance criteria, model or effort when relevant, prohibited actions, and report path.

Worker briefs must not silently restrict applicable user rules. Narrower file ownership is allowed, disabling a user rule is not; name any conflict with host permissions and leave the affected step explicitly pending.

Before starting, check plans, reports, and handoffs for assigned wave numbers and reserve the next unused number in the plan. Each project has one sequence across hosts and sessions: "Wave 9" and "Codex Wave 9" cannot be different waves. A continuation keeps its wave number; serialize allocation.

<!-- rule:WV-02 -->
## Capacity and ownership

Read the host's actual agent inventory and machine constraints. Never promise more parallelism than exists. One agent owns each writable path. Partition by files and independently testable outcomes. Serialize builds, shared test state, mutable services, integration, and release actions.

<!-- rule:WV-03 -->
## Direct workers and optional guardian mode

Direct workers suit independent packets. Guardians suit packets that need worker coordination, review, or integration. Do not add a guardian layer merely for labels.

Label each agent the same way in the plan and in the report: `A · Topic · Model/effort`.

Expensive builds and tests run behind a shared project lock held by the role the
plan names. A directory lock is atomic; the PID inside it makes an orphaned lock
recognizable after a crash without anyone removing a live foreign lock:

```sh
L=/tmp/<project>-build.lock
while ! mkdir $L 2>/dev/null; do
  P=$(cat $L/pid 2>/dev/null); [ -n "$P" ] && ! kill -0 $P 2>/dev/null && rmdir $L 2>/dev/null; sleep 30
done; echo $$ > $L/pid
… build/tests …; rm -f $L/pid; rmdir $L
```

**Waiting means waiting, never reporting.** Whoever is queued on the lock does
not file a "blocked" interim note and does not start a second attempt alongside.
Run tests through the project's own test script rather than the raw toolchain
command, and set `TMPDIR=/tmp`. **One build per topic guardian, at the very end —
not one per worker:** the guardian collects the worker results and builds once
over the integrated state. Guardians end their own wait loops and background
processes before writing the report; a report filed next to a still-running
background run of one's own is not a report.

Projects may explicitly opt into **guardian mode**. In that mode, substantive research, analysis, implementation, QA, visual inspection, reports, and handoff writing go through a guardian and its workers. The main session limits itself to concise coordination, necessary decisions, and batched acceptance; it does not duplicate detail work in parallel. Use short self-contained briefs and automatic result delivery. Do not ask for status before 25 minutes unless there is a real blocker. If slots are unavailable, report the host limit and queue or reduce the wave instead of doing duplicate work.

<!-- rule:WV-04 -->
## One build slot

Exactly ONE build runs at a time. The limit is memory, not agent count: measured
once on a memory-bound laptop, two concurrent builds of a compiled project left
the machine unusable for hours, while ten thinking agents barely registered.
Earlier editions of this skill allowed two slots; one slot replaces them.

- **The lock belongs in the project's test script, not in the worker prompt.** A
  prompt is a request — in one measured wave six of fourteen worktrees built at
  the same time despite it. A script is a gate every worker passes through.
- **A final build counts only when it reached the tests.** A run that aborts
  before the first test (tooling, cache, environment) is not a final build and is
  repeated within the WV-17 retry limit; whoever changes anything after their run does a second one. Both runs
  go in the report. The rule saves load; it must never suppress evidence.
- **One build per topic owner, at the very end** — not one per worker. The owner
  collects the worker results and builds once over the integrated state. Workers
  and subagents do not build beyond a syntax or parse check.
- **Cap concurrent workers** by actual host slots, ownership and fresh machine
  telemetry (WV-14). A fixed laptop heuristic is not a host capacity limit.
- A paused build keeps its memory; pausing helps the CPU, not RAM. The answer is
  not to start the second build at all.

The slot itself, claimed after at most one predecessor is still unfinished:

```sh
TRASH=<project trash directory>               # never rm; move corpses here
M=/tmp/<wave>-done; PRED="a b"                # my predecessors in build order
while [ "$(for v in $PRED; do [ -f $M-$v ] || echo x; done | wc -l)" -gt 1 ]; do sleep 30; done
L=""; while [ -z "$L" ]; do
  for s in 1; do C=/tmp/<project>-build-$s.lock
    if mkdir $C 2>/dev/null; then L=$C; break; fi
    P=$(cat $C/pid 2>/dev/null); [ -n "$P" ] && ! kill -0 $P 2>/dev/null && rmdir $C 2>/dev/null
    [ -f $C ] && mv $C "$TRASH"/lock-corpse-$s-$$   # file corpse instead of directory
  done; [ -z "$L" ] && sleep 30
done; echo $$ > $L/pid; uptime
… build + targeted tests …
rm -f $L/pid; rmdir $L; touch $M-<me>
```

A lock directory whose pid no longer exists is cleared with `rmdir`. A lock that
exists as a FILE instead of a directory is a corpse: move it to the project's
trash directory, never `rm` it. Wait in the foreground (repeat the wait command;
a host timeout of up to 600000 ms is fine), never detached, and never report
before the build finished. Log `uptime` before the build, and compare load
average and wall-clock duration against the previous wave in the report.

## Execution and integration

Start independent packets together only when the host supports it. Workers must stop before touching unowned files. A result report states changed paths, tests, evidence, limitations, and unresolved dependencies. Integration verifies the diff and reruns the smallest meaningful combined checks. A start notification or worker claim is not acceptance evidence.

<!-- rule:WV-05 -->
## Communication

At wave start, create the interjections file as `.md` in the project root and open it in an editor the user can type into (on macOS: `open -a TextEdit "<full path>"`, never a read-only viewer such as a cmux markdown tab), never as an RTF inbox; it is the only inbox until the next handoff. Read only saved additions; append replies in that same Markdown file with `Neue Zwischenrufe gelesen: ja/nein`, `ZWISCHENRUFE BIS HIER BEARBEITET — <time>`, and `AB HIER NEUE ZWISCHENRUFE` plus an empty `>>>` line. If the editor has unsaved input or its state is unknown, defer the append; never save or close it. Follow HF-07.

Let host completion delivery carry routine results. Send updates for a real blocker, a decision that changes scope, or a material risk. Keep the user-facing thread focused on choices and verified outcomes. User instructions override generic delegation preferences for that workflow. On every wake-up of the main session, check the interjections file's modification time and read it if it changed, before acting or reporting (user rule of 2026-09-13). Never watch the file itself: no monitor, file watcher, or save hook may wake the session because the user pressed Cmd-S — a save is not a request and must cost nothing (user rule of 2026-09-23). Read it only on a wake-up that happens anyway.

<!-- rule:WV-06 -->
## Permissions build agents actually need (2026-09-14)

A worker that cannot build delivers unverified code — more expensive than any
permission you saved. Settle these four points BEFORE the wave starts and write
them into every worker's brief:

1. **Write access to tool caches.** Compilers and package managers write outside
   the working directory (e.g. `~/.cache`). Without that right every test run
   dies before compilation. Grant it explicitly at the host (Codex: `--add-dir`).
2. **Resolve nested sandboxes.** An agent already inside a sandbox cannot let a
   tool open a second one. Typical evidence: `sandbox_apply: Operation not
   permitted`. The fix is the tool's own option to skip its internal check — not
   disabling the host sandbox. Put that option verbatim in the brief, and add
   that failed attempts do not count against the build-once rule.
3. **Require intermediate commits.** Workers that commit only at the end lose
   everything on any abort. Commit after each finished point; squash at the end.
4. **Clarify process lifetime.** Background processes of the main session can die
   with it. Check whether started workers survive an abort of the main session,
   and do not run long jobs next to abort-prone background commands.

Evidence 2026-09-14, wave 62: three workers delivered unverified code (point 2),
three more lost a quarter hour of work each (points 3 and 4).

<!-- rule:WV-07 -->
## Cap and measure load (2026-09-14)

Build slots cap the number of builds, not the number of processes. A single
build starts as many compiler processes as the machine has cores — two
concurrent builds bring the user's machine to its knees. Evidence 2026-09-14,
wave 62: two build slots on twelve cores produced sixteen compiler processes and
a load average of 104; the user could barely work.

So, in addition to the slots:

1. **Cap jobs per build.** At most a quarter of the cores per build (`-j 3` on
   twelve cores), so two builds together leave half the machine free. The option
   belongs in every worker's brief.
2. **Build politely.** Start builds and tests at low priority (`nice -n 10`) so
   the user's interface keeps precedence.
3. **Measure before and after.** Note the load average at wave start and at the
   end, and put it in the wave's measurement. A load above the core count means
   the wave was too wide; the next one runs with fewer concurrent workers.
4. **The machine belongs to the user.** Noticeable slowdown is a blocker, not a
   blemish: renice running builds (`renice +15`) instead of killing them, and
   narrow the wave immediately.

<!-- rule:WV-08 -->
## One smoke test before the wave (2026-09-14)

Before the wave starts, have ONE worker run the smallest real build-and-test —
not the main session, but a worker under exactly the permissions every worker
will get. Only when that run compiles do the others start.

Evidence 2026-09-14: without a smoke test four guardians set off, all four hit
the same sandbox obstacle, and the cause surfaced only an hour later. A single
smoke test would have shown it in three minutes. The same failure had occurred
in the previous wave — in another form, with the same effect: unverified code.

Check three things in the smoke test and record them in the wave plan: the
worker can write where the tooling must write; it can build and test; its
process survives an abort of the main session. Repeat the smoke test whenever
host, model, or permissions change.

Second lesson from the same day: the width of the wave is not the problem, the
load is. With a capped job count per build (WV-07) more workers run at once
without paralysing the machine — twelve topics in three batches cost more wall
clock than twelve in two.

<!-- rule:WV-09 -->
## Pre-flight before the first worker starts

Run this list once, before any worker is launched. Each item cost a measured
wave hours when it was skipped:

1. **Prime the tool caches.** Make sure prebuilt native modules the agent CLI
   needs are already in its plugin cache; otherwise every worker triggers its own
   package install (measured once: about 1500 processes and a load average of
   148). The same holds for compiler module caches: rename or clear stale ones
   before the wave, not during it.
2. **Smoke-build in a directory no worker will use.** A worker editing the file
   the smoke build is compiling invalidates the smoke test. See WV-08.
3. **Set the toolchain environment explicitly** in front of the test script in
   secondary working directories, where a bare call may pick the wrong toolchain.
4. **Confirm the four permission points of WV-06** and write them into every brief.
5. **Write one rules file for the workers and version it** — append the wave
   number, never copy the file. A copied file resurrects sentences the user has
   since forbidden. Workers leave stray unrelated files alone and always commit
   with an explicit file list, never with a catch-all add.

<!-- rule:WV-10 -->
## Wave choreography: start per topic, merge early, build late

Waiting, not building, is the cost of a wave. Measured with one build slot and
ten topics:

- **Start each worker as soon as ITS pre-work is ready** (the file:line list for
  its topic), not once the whole wave is planned. Staggering then comes for free
  and the first build starts minutes in.
- **Workers build in the foreground and never poll in the background.** The build
  queue is silent, so a worker that backgrounds sleep/poll loops re-wakes itself
  and its neighbours: one observed worker produced a loop every six seconds and
  drove the load average past 40, and a finished worker kept being woken at a
  large context each time. Put the ban verbatim in every brief. If a worker still
  loops, stop it, kill its loops, and run its final test yourself; its commits are
  safe.
- **Reuse built directories instead of creating fresh worktrees.** A copied build
  directory is not reused in a new path (absolute paths inside), so the first
  build there is a full rebuild — with one slot, five fresh worktrees are hours of
  queue. When a worker finishes, branch the next topic inside ITS directory and
  build incrementally. Stack a topic on a predecessor's branch when both touch
  the same file, and stop the finished worker's leftover processes before reusing
  its directory (look for shells whose command mentions its log file, not only
  its folder).
- **Order the wave by expected duration, longest first** (user, 2026-09-22 00:56). Estimate each topic's
  length while writing the plan, start the three or four LONGEST topics first, and keep the remaining slot
  or two for the short ones, fed one at a time. Starting the quick topics first leaves the long ones to
  finish alone at the end, and the wave's bundle waits for a single straggler. In his words: "die drei
  längsten zuerst starten und die kurzen immer nur einzeln im fünften Slot laufen lassen".
- Give the longest-running topic guardian first access to the build slot, then the next largest.
- **Every launcher must close the agent's stdin** (`< /dev/null`). Measured 2026-09-22: six agents launched
  without it printed `Reading additional input from stdin...` and then sat for three and a half hours with
  0.16 s of CPU time, while the build slot stayed free. A hung agent looks exactly like a busy one.
  Therefore also: **watch the first two minutes.** After starting a batch, check that each agent's log has
  grown past its first line; a log that never grows is a hang, not patience. And never let the main session
  idle on "no notification arrived" — schedule a check.
- **Merge early, build late.** Merge every finished topic into the wave branch
  immediately, merge only, no build; conflicts then surface one at a time. Use an
  explicit merge message: a default merge message silently drops required trailers.
- **State the file boundaries in every assignment** ("do not touch: …"). Six
  parallel topics with explicit boundaries produced zero conflicts.
- **Never edit sources in a directory where a build is running.** Put a late fix
  in a free built directory on its own branch and merge it after the suite.

<!-- rule:WV-11 -->
## Keep the first full suite green

Per topic, the wave is only as fast as its first full suite; in a measured wave
six topics built and merged in half an hour and then took four full suites to go
green. The levers:

- **Search for stale contracts before building.** A worker that changes visible
  texts, menu titles, messages, layout order, asset dimensions, or the NUMBER of
  built-in items greps the test tree for the old string or identifier BEFORE its
  build, adds every hit to its test filter, and rewrites it to the new, equally
  sharp contract. The lead repeats that search across all worker reports before
  the first full suite. Stale contracts in old tests are the most common cause of
  extra suites.
- **A test that fails twice is not "flaky under load" until proven.** One
  repeatedly failing test turned out to be a real collision in a short random
  suffix. Never install on a red full suite, however plausible the excuse.
- **A topic filter does not cover older tests a worker edited outside it.** List
  them in the merge notes; the full suite is their first real run.
- **Re-check every "not found" an agent reports** with one search of your own
  before acting on it.
- **Evidence before the assignment.** For a crash or a hang, read the crash
  report and the application's diagnostic log first; the assignment then states
  the cause as proven, likely, or guessed. Topics that ran on guesses cost whole
  waves; a proven backtrace was fixed in minutes.

<!-- rule:WV-12 -->
## Closing a wave

All workers done, **required independent reviews accepted**, and the full suite green means finish without asking: build,
self-test, install, publish, and write the handoff. Ask only on an unclean finish
— red tests, an unresolved finding, a worker reporting blocked — and then deliver
no artifact but the question, with what is missing and a proposal.

Self-test the finished artifact itself, not the working tree, before installing
it, and read the exit code directly from the run rather than from a summary line
that can be truncated or rewritten.

The inbox follows the same clock as the wave: between handoff and wave start the
handoff is the only inbox; the interjections file is created and opened as `.md` at wave start and is
the only inbox until the next handoff.

<!-- rule:WV-20 -->
## Overlapping waves: handoff before the full suite, hosts never idle (user, 2026-12-06)

As soon as every topic is merged and only the full suite, visual check, and build remain, the lead does not wait for them. The order is:

1. **Write the handoff first.** Write the handoff with all user questions while the full suite runs. List the full suite, visual check, and build under "Running and pending". After the build, add only a short addendum: version, install, and test items.
2. **Start the next wave at once.** Right after the handoff, start the next wave with the topics that do not depend on the user's answers, and create its new interjections file. Add the dependent topics once the answers arrive.
3. **Keep the merge folder free while the full suite runs.** The new wave works in its own worktrees and tests on the other hosts. Merge only after the full suite and the build.

In the user's words (20:30): the test laptops "eher still" (mostly idle) "das muss ja eigentlich nicht sein" (that need not be).

**Clean up worker folders immediately.** Once a topic is merged and its folder is certainly no longer needed, move the folder to that host's Löschbar folder right away. This applies to the worktree on the build host and to the test copies on the test hosts. Use absolute paths over remote shells. Keep any folder that will be needed later. Reason: the user empties Löschbar and the trash while the hosts are quiet.

<!-- rule:WV-13 -->
## Interjections during a wave: questions first, addenda, small-task lane (user, 2026-10-08)

The point of the interjections file is that the user stays creative for hours while agents work. Three rules keep that from stalling:

- **Questions first.** When the lead reads an answered handoff or new interjections, it first extracts every NEW user question. Whatever it can answer itself it answers immediately, in parallel with the wave start: in the chat and as a copy in the interjections file under `Antworten zu deinen Fragen A, B, C …`. Topic workers may add deeper answers later. In his words (22:50): "sobald dann so eine Zeit vergeht dazwischen vergisst man schon wieder was man gefragt hat".
- **Addendum or follow-up.** An interjection that belongs to an assignment not yet started goes into that assignment's brief file as a dated `Nachtrag` with the verbatim source line. One that belongs to a running assignment becomes a follow-up assignment; never edit the brief of a running worker.
- **Small-task lane.** Of N concurrent agent slots, one takes only small items, one after another (questions, small fixes), so small things never wait for the end of the wave. Long and hard assignments start first on the remaining slots (WV-10).

See [Codex](codex.md), [Claude Code](claude-code.md), [model routing](model-routing.md), and [evidence scope](evidence-scope.md).

<!-- rule:WV-14 -->
## Adaptive starts within hard host limits

Agent slots, writable lanes and build slots are separate limits. Record the host's actual total slots (including coordinators and reviewers), its current agent inventory, authorized writable paths, ready dependencies and the single build lock. Process-name counts are observations, not an agent inventory. A night-time preference for eight or nine workers never expands host capacity or grants extra access.

Before EVERY start, and after a completion when another task is ready, take timestamped machine readings and check ownership again. Record the original measurements, their units, age, read failures and decision. On macOS an authorized adapter can read memory_pressure, vm_stat, vm.swapusage and load; a free-percentage reading alone does not establish pressure status or exact physical RAM occupancy. Compare swap usage AND swap-out counters: decreasing allocated swap can hide ongoing swap-out activity. Missing or stale readings mean hold, not zero.

Choose project-specific thresholds explicitly. A conservative trial policy is: normal pressure, reported free percentage at least 25, one-minute load below logical CPU count, and no growth in swap usage or swap-outs across two consecutive intervals. Three real readings are needed for two intervals. A proposed freshness limit of 120 seconds and minimum interval of 30 seconds prevent old or near-simultaneous probes from being treated as sustained recovery; these are trial choices, not OS standards. Warning/critical pressure, insufficient reserve, growing swap, missing telemetry or no free host slot means no new start. Existing workers are not killed. A timeout must leave the decision on hold, never force a start.

If all gates allow, start ONE ready worker and then measure again before another. Prefer the longest ready task; use the small-task lane only within the same gates. Change day/night budgets only with recorded authorization and comparable measured results. Do not interpret a wish to use more memory as permission to bypass pressure, swap, CPU, host or file gates. Retain one build at a time regardless of worker count.

Sample on natural control points. A minute-by-minute promise needs an actually supported, authorized scheduler; otherwise record measurement gaps. Never install monitoring or create polling loops, wake-ups or cache keepalive jobs merely by loading this skill. No token, quota, cache or cost savings may be claimed without attributable measurements and a comparable baseline.

**Example from one measured wave** (a laptop with 18 GB RAM and 12 cores, 57 packets, 60 agents in 5.5 hours, readings taken before each start, not every minute):

| Reading | Value |
| --- | --- |
| Concurrent agents | peak 11–12, mostly 4–6 |
| Reported free memory | 32–72 % |
| Swap | 3.5 GB at start, peak 7.9 GB while several builds overlapped |
| One-minute load | mostly 4–7, peak 12.95 |
| Start gate on hold | 7 readings in 5 phases, about 3.5 minutes in total, never longer than 90 s |

What it taught: memory hardly slowed that wave; long dependent chains did — late in the run only 1–3 agents were busy because the rest waited in chains of nine. Plan chains of at most four to five packets, more chains in parallel, the longest first. Swap-out counters grew three times while allocated swap fell, so check both. A night budget may be higher than a day budget because the user is not working on the machine, but it still passes the same gates. One build at a time stays.

<!-- rule:WV-15 -->
## Independent acceptance before a completion claim

Write acceptance cases from the user's expected behavior before implementation. Pin the delivered artifact by immutable commit or file hashes; synthetic screenshots include mode, accent, dimensions and capture time. A fresh reviewer gets the user expectation, safe synthetic cases, exact candidate and permitted read-only tools. It receives no writer conversation, proposed cause, fix description, implementation report or earlier reviewer findings before submitting its first findings. Use a clean context, not an inherited full-history fork. Behavioral inspection comes first; code inspection, if needed, follows the independently recorded observations.

**A finding counts only with a red test.** Before anyone fixes it, the finding is reproduced as a failing (red) test or a recorded reproducer; then the fix turns it green. A finding that cannot be made red is a false alarm or a measurement gap, never a silent fix.

Record each finding as confirmed defect, disproved claim (false alarm) or unresolved measurement gap with reproducer and evidence. Absence of a report is unknown, not zero defects. Keep unique defects separate from duplicate findings and test-environment failures. Measure confirmed defects and false alarms against all adjudicated findings; disclose open findings and coverage. A static picture cannot establish animation, focus or multi-display behavior.

The project plan decides which reviews are required. Example from one project: every packet gets a fresh reviewer from a second model family at high effort; difficult or uncertain packets and explicitly marked rows additionally get an independent third reviewer. Availability must be verified; no cross-provider bridge is assumed. Both inspect the same candidate and submit separately before comparing. An unavailable required reviewer or unresolved disagreement blocks acceptance; majority agreement does not replace a test.

After a fix, pin the new candidate, rerun the relevant checks and review affected behavior again. Integration, the final suite and native or web acceptance bind to the final candidate. Required reviews and critical evidence must be reconciled before a finished handoff. The instruction to close with outstanding reports recorded as pending permits a truthful checkpoint, not skipping required gates or marking an unfinished wave complete. Build, installation, publication and push still require their existing authorization.

<!-- rule:WV-16 -->
## Launcher scripts: probe before the wave

A launcher that starts many agents fails for all of them at once. In one wave a typo cost every second-model start in the first 51 minutes: a closing typographic quote sat directly after a variable name, and under `set -u` Bash reported `unbound variable`. The default Bash 3.2 on macOS reads the first byte of a non-ASCII character after `$NAME` as part of the name (reproducible: `bash -uc 'RUN=x; echo "$RUN“"'` fails, `${RUN}“` works).

- Write `${NAME}` whenever any character other than a space or plain ASCII punctuation follows a variable; always before quotes, umlauts or other non-ASCII text.
- Keep `set -u` in launchers: it turns the mistake into an immediate error instead of an empty value.
- Before the wave, run the launcher once with a trivial probe packet and check that the agent really computed (a log line with its answer), not only that the waiting process ended. "Finished" from a waiter is not proof that the worker ran.

<!-- rule:WV-17 -->
## Three failures at the same obstacle

After three failed runs of the same step with the same obstacle (test, error or dependency), stop that step: no fourth attempt, including a renamed command or another blind variant. Preserve the full relevant error, command, exit status and candidate revision in the report. Separate evidence from hypotheses and label their confidence; name the next measurement that would distinguish them. Report the affected assignment as blocked. The lead decides the next action or model change within existing authorization. A changed cause needs new evidence; changing a parameter does not reset the counter. Waiting normally for a held lock is not a failed run. Required checks remain pending; the retry limit never makes an unverified result complete.

<!-- rule:WV-18 -->
## Tempo: measure before optimizing

Record total time from requirement to accepted change and, where available, lock wait, build, tests and rework separately. Use measured timestamps/durations; retain source, units, sample size, cache state and failed attempts. Missing measurements stay unknown. Planning estimates are labeled estimates and never become measured savings.

Choose the largest proven bottleneck by expected gain, effort and risk. Reuse valid evidence and existing project runners; make the smallest complete change without adding tools by default. Compare the same task and acceptance before/after; distinguish cold, warm, unchanged and representative-change builds when measuring builds. Run the relevant targeted checks and all mandatory integration/review gates. Later relevant changes invalidate affected evidence. Once those pass and no relevant finding remains, end extra checks and report the next measured bottleneck. This rule grants no builds, monitoring, dependencies or publication beyond the assignment.

<!-- rule:WV-19 -->
## Chain continuity: visible stops and independent starts

For authorized chained work, persist every successor and its local dependencies before launch (for example, in a `ketten-nach` manifest). Use a host-supported chain starter whose lifetime is independent of the coordinating workflow agent; verify that lifetime in the dry-run/probe. A dead coordinator must not silently strand ready successors. Unrelated chains keep their own gates; an affected chain does not stop the whole wave.

- **Visible stop.** A confirmed dead or stopped chain writes `⛔ Kette tot` with time, run ID, chain/job, attempt, cause and next action into the wave log. Unknown process state is reported as unknown, never treated as dead.
- **Successor check.** At a natural status checkpoint, flag an accepted predecessor with no started successor for more than 15 minutes. Check current report/exit, process state, local dependencies, required approval and capacity. The threshold prompts investigation; it neither kills an agent nor grants a restart. Normal lock waiting is not a dead chain. This exception concerns chain continuity, not routine worker pings before 25 minutes (WV-03).
- **Dry-run paths.** Check that every declared working directory/worktree and required source actually exists, with the expected base/branch and access. A missing path fails preflight; do not silently create a replacement worktree or use a similarly named directory.
- **Complete brief.** Include absolute working/read/write/report paths, including foreign repositories, required tools and approved access route, host permissions, model/effort, prohibitions and acceptance gates. Describe access requirements without copying credentials. Missing access stays explicit.

Scope status and completion evidence to run + job + attempt; old blocked/finished markers cannot decide a new attempt. Loading this rule creates no scheduler, monitor, agent or script replacement. Use existing authorized checkpoints; activation and runtime acceptance remain the lead's responsibility.

## Staggered operation: 5–6 agents, build queue, small-task lane (user, 2026-10-21)

> "work with five to six agents at the same time, but not all building or starting at once — one after another, with smaller agents doing other things in between" (user, 2026-10-21, translated)

- **Cap:** at most 5–6 agents at once, of which at most 4 are build agents.
- **Stagger starts:** roughly one start every 10 minutes, never all at once.
- **Build lock as a queue:** builds pass one lock in arrival order; the next waits instead of failing.
- **Small-task lane:** alongside, agents without builds (concepts, web, research) fill the gaps.
- **Foreground waiting:** a build agent waits for the lock in the foreground and never ends its turn while waiting.
- **Hang diagnosis:** helper process at 0 % CPU and the main thread asleep in the run loop (check with `sample`) → terminate the helper process, then continue.
- **Stack follow-ups:** a follow-up task runs in the same already-built folder on top of its predecessor's branch.
