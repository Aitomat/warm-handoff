# Model Routing

<!-- rule:MR-01 -->
## Route by task and evidence

Choose a model for the task's reasoning depth, latency, tool use, and verified availability. Use a faster model for bounded transformations and a stronger model for ambiguous integration or review only when the host offers it. Do not encode a personal model lineup as a universal rule.

<!-- rule:MR-02 -->
## Keep three scopes separate

1. **API specification:** published model context window, features, and supported tools.
2. **Client or host boundary:** models, reasoning settings, context, caching, and tools the current product exposes.
3. **Session measurement:** request counts, tokens, cache behavior, or elapsed time observed in this run.

Never convert one scope into another without direct evidence. Unknown effective limits remain unknown.

<!-- rule:MR-04 -->
## Assignment
Honor exclusions stored in project rules or memory, including defaults and fallbacks. Only the user may make a task-specific exception. Follow the project settings in AG-03. Check actual availability and record choices in the plan. Effort in a brief is a request. Verify the host setting or use an explicit supported `--effort` launch. Topic guardians own proof, build, tests and report. Use the merge suite as shared check without extra guardians by default.

<!-- rule:MR-05 -->
## Check availability

Verify availability before each launch. If work stalls, check logs and output first. Start a replacement only after the previous run has ended and ownership is clear.

<!-- rule:MR-03 -->
## Check at source
Verify changing platform figures against dated primary documentation for the selected product and model (EV-02). Measure the actual session separately.
