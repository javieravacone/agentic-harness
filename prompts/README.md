# Prompts

Reusable Copilot prompt files. `/install-harness` (in [`../.github/prompts/`](../.github/prompts/))
copies them into `.github/prompts/` of a work repository together with their skill; then run them in
Copilot Chat with `/<file name without .prompt.md>`.

## Registry

Prompts that use the same skill are listed in the order you run them.

| Prompt | Purpose | Uses | Status | Last reviewed |
| --- | --- | --- | --- | --- |
| [`lineage-map`](lineage-map.prompt.md) | 1. Export the catalog and build the lineage of an issue | `sql-server-lineage` skill | Draft | 2026-11-05 |
| [`lineage-gap-review`](lineage-gap-review.prompt.md) | 2. Add cited dependencies the catalog cannot see | `sql-server-lineage` skill | Draft | 2026-11-04 |
| [`lineage-to-archify`](lineage-to-archify.prompt.md) | 3. Optional: draw the lineage as an Archify dataflow | `sql-server-lineage` and `archify` skills | Draft, Archify pending audit | 2026-11-04 |
| [`citrix-3-harness-audit`](citrix-3-harness-audit.prompt.md) | Inventory the Citrix Copilot harness and compare it with the proposed kit without applying changes | User-provided environment evidence | Draft | 2026-11-10 |
| [`harness-precedent-learning`](harness-precedent-learning.prompt.md) | Improve an existing harness with precedent discovery, architecture checks, reviewed learning, and a regression evaluation | Existing harness and authorized repository evidence | Draft | 2026-11-17 |
| [`dbt-dagster-domain-agent`](dbt-dagster-domain-agent.prompt.md) | Diagnose a failed pipeline change and establish an evidence-backed specialist with mandatory, verified routing | Existing OpenSpec change, repository conventions, and runtime capabilities; supply the incident inside the work environment | Draft | 2026-11-18 |
| [`pstack-minimal-mr`](pstack-minimal-mr.prompt.md) | Map domain owners across two repos and review feature MRs for necessary production changes, reuse, and behavioral evidence | Standalone bootstrap for chat; selected pstack practices included, no plugin required | Draft | 2026-11-20 |
| [`domain-owner-workflows`](domain-owner-workflows.prompt.md) | Verify and wire domain owners to feature, refactoring and performance workflows | Standalone chat bootstrap; existing domain agents, procedures and local OpenSpec evidence | Draft | 2026-11-21 |
| [`shared-python-diagrams`](shared-python-diagrams.prompt.md) | Reuse a Python diagram renderer for create/update in two products; prepare one PR/MR per changed repo after manual acceptance | Standalone bootstrap; approved local product and shared repo checkouts | Draft | 2026-11-22 |
| [`install-data-app-frontend`](install-data-app-frontend.prompt.md) | Copy the reviewed frontend design skill into one approved personal or project location, then verify discovery | Catalog bootstrap (paste into Copilot); not installed with the skill | Draft | 2026-11-27 |
| [`audit-harness-memory`](audit-harness-memory.prompt.md) | Audit the harness and wire private capture into the existing orchestrator | Local evidence and approved internal journal | Draft | 2026-11-27 |
| [`feature-pr-retrospective`](feature-pr-retrospective.prompt.md) | Reconstruct an issue and PR from UI to data, producing traceable findings without edits | Authorized internal issue, revision history and review threads | Draft | 2026-11-27 |
| [`weekly-harness-improvement`](weekly-harness-improvement.prompt.md) | Rank observed failures and prepare a measured, reviewable improvement batch | Private failure journal; manual weekly invocation | Draft | 2026-11-27 |
| [`recreate-expense-dashboard`](recreate-expense-dashboard.prompt.md) | Recreate the administrative expenses report from visual specifications, wireframes and sample figures | Standalone offline prompt; routes the seven [dashboard skills](../skills/web-dashboards.md) by stage | Draft | 2026-12-17 |
| [`polish-dashboard`](polish-dashboard.prompt.md) | Fix spacing, edge padding, typography, alignment and corner radii on a dashboard that already works | Standalone offline prompt; use only the matching [dashboard skills](../skills/web-dashboards.md) on the existing UI. No rebuild needed. | Draft | 2026-12-17 |

Status values: `Draft` (not yet used on real work), `In use`, `Retired` (keep the file, say why).

### Failure-learning loop

Paste each prompt body into Copilot if the target runtime does not load prompt files. Make the [journal contract and blank record](references/failure-journal.md) available inside the approved environment; never fill it with client data in this catalog. Start with the harness audit, run the read-only retrospective on the selected feature, then use its evidence to approve only the missing setup. Once capture has been wired and verified, the orchestrator records observations during ordinary work. Run the weekly prompt yourself to decide which systemic improvements to promote. No scheduler or cloud service is installed.

## Adding a prompt

1. Copy [`TEMPLATE.md`](TEMPLATE.md) to `<kebab-case-name>.prompt.md`.
2. Start from a real problem: who, when, what it costs, what the symptom is.
3. Ask for evidence (`path:line`) and say what the model must not do.
4. Add a row to the registry. Update *Status* and *Last reviewed* after each real use.

Never put internal data, code, names, architecture or credentials from client work in a prompt.
Use `${input:...}` placeholders and fill them inside the client environment.
