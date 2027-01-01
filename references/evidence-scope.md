# Evidence Scope

<!-- rule:EV-01 -->
## Evidence classes

- **Source fact:** exact user text, repository content, or official documentation.
- **Observed state:** current command, tool, UI, or test result with date and environment.
- **Inference:** a conclusion derived from source facts or observations.
- **Unknown:** a value the available evidence does not establish.

Label inference explicitly. Prefer primary documentation for changing platform claims.

<!-- rule:EV-02 -->
## Time and product boundaries

Add a verification date to model, caching and product-capability claims. Name the product surface: API, desktop client, CLI, subscription plan, or current host session. A fact from one surface does not automatically apply to another.

If requested, stamp the first reply once per request or batch. Read `date` when writing, even after a long step.

<!-- rule:EV-03 -->
## Completion evidence

Match the claim to the check. A renderer test proves generated RTF structure; an AppKit continuation test proves save/reload style behavior; a manual target-app test proves paste behavior. File existence does not prove content, and a worker report does not replace integration verification.

Count at source (all pages, even if a preview shows four). Record artifact or command, revision and final exit status for that run. Until then report running or unknown. Name any missing check.
