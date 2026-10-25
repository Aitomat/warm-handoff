# Model Routing

<!-- rule:MR-01 -->
## Route by task and evidence

Choose a model for the task's reasoning depth, latency, tool use, and verified availability. Use a cheaper or faster model for bounded transformations and a stronger model for ambiguous integration or review only when the host offers it. Do not encode a personal model lineup as a universal rule.

<!-- rule:MR-02 -->
## Keep three scopes separate

1. **API specification:** published model context window, features, and API pricing.
2. **Client or host boundary:** models, reasoning settings, context, quotas, caching, and tools the current product exposes.
3. **Session measurement:** request counts, tokens, cache behavior, elapsed time, or cost observed in this run.

Never convert one scope into another without direct evidence. Unknown effective limits remain unknown.

<!-- rule:MR-04 -->
## User exclusions and real effort

When the user excludes a model, do not use it for any task, including as a subagent default or fallback, unless the user explicitly names it again for a specific task. Keep the exclusion list in memory or project instructions, not in this skill. Treat an effort level as assigned only when the host actually sets it. If a subagent tool inherits the main session's effort, "low/medium/high" in a brief is only a request; say so, and use a launch with an explicit parameter, such as a command-line agent with `--effort`, when the level matters. Extra guardians above topic guardians are not a default: each topic guardian proves, builds, tests and reports on its own, and the merge's full suite is the shared check.

Default lineup (user decision 2026-09-27; replace it in project instructions if yours differs): lead and guardians run Claude Opus 5.5 at medium effort. Escalate hard items to Opus at high effort or to Codex GPT-6 Astra at medium effort. Fable only when the user names it for the task. The Agent tool inherits the main session's effort, so a real level needs its own launch: `claude -p --model opus --effort high` (or `medium`).

<!-- rule:MR-05 -->
## Usage-window guard for second-provider agents

Accounts with a usage window (for example a Codex 5-hour window) can run dry mid-wave; an agent on an exhausted account then idles for hours while the lead believes it is working. Therefore:

- Before every launch on such an account, read the current usage. From about 85 % start no new run there: give the task to another model or wait for the reset.
- The launch script enforces this itself instead of relying on memory. Example: a project build launcher calls `scripts/codex-limit.sh --kurz` first and, above the threshold, exits with code 4 and writes one line to the wave log.
- At every status report or wake-up, check running runs for stalls: modification time of their log and output, plus limit or capacity messages in them. A run stuck on quota is replaced, not waited for.
- State the usage-window level per provider in the handoff's token overview.

<!-- rule:MR-03 -->
## Current verified notes

Checked 2026-09-11 from official primary documentation only:

- OpenAI API pages list GPT-6 Astra and GPT-5.6 Sol with 1,050,000-token context windows. This does not establish a Codex host limit.
- OpenAI API prompt caching for GPT-5.6 and later documents a 30-minute minimum/default retention and automatic caching for eligible prefixes starting at 1,024 visible input tokens. This does not establish cache behavior or billing for a Codex subscription.
- Anthropic documents model-dependent Claude context windows up to 1M tokens and separate Claude Code cache defaults for main subscription conversations and other interactions. These do not establish the live session's cache or quota.

Sources: [GPT-6 Astra](https://developers.openai.com/api/docs/models/gpt-6-astra), [GPT-5.6 Sol](https://developers.openai.com/api/docs/models/gpt-5.6-sol), [OpenAI prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching), [Claude context windows](https://platform.claude.com/docs/en/build-with-claude/context-windows), [Claude Code prompt caching](https://code.claude.com/docs/en/prompt-caching).
