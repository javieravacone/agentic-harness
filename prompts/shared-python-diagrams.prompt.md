---
agent: 'agent'
description: 'Share an existing Python diagram generator across two products; prepare local branches for manual testing and one PR or MR per changed repository.'
---

# Share a Python diagram generator without changing its visual style

Run this in **local IDE agent mode** with the authorized work checkouts open. If prompt files are unavailable, paste the body into an approved chat and supply the three inputs there. Do not implement the pilot in this harness catalog or use a cloud agent that automatically publishes a branch or request.

- Source product (owns the current generator): `${input:sourceRepo:Local source product checkout}`
- Second product (will reuse it): `${input:consumerRepo:Local second product checkout}`
- Shared standards repository: `${input:standardsRepo:Local shared standards checkout}`

## Outcome and delivery rule

In either product, a developer can ask Copilot to **create a new architecture diagram or update an existing one**, without naming a skill. Copilot edits a product definition; the existing Python drawing code renders it. A developer can reproduce the image without Copilot.

Use **one local feature branch and, after approval, exactly one PR/MR per changed repository**. A branch may contain several cohesive commits; there is no target commit count. Do not create a PR per commit, stacked PRs, or a tracker PR. If the shared repo already has a usable revision, leave it unchanged: only the two products need PRs. If it needs changes, include its single PR in the proposed scope and obtain approval before editing it.

## 1. Inspect and capture the reference

1. Inspect the local checkouts, current branches, working trees, instructions and `.gitmodules`. Identify the real default/target branches and existing submodule paths. Preserve unrelated changes. Ask if a required checkout, reference or base cannot be identified locally.
2. Find the source product's Python generator, simplest approved platform diagram, documented render command, dependencies and assets. Identify which functions draw the diagram and which lines define the product architecture. Find the second product's architecture evidence. Cite `path:line` for claims about code; do not guess services, paths, commands or library names.
3. Record the original output and render environment for a before/after comparison. Keep evidence in the authorized work environment. If the source diagram cannot be reproduced, report the blocker before refactoring. Present the proposed files, local branches and eventual PRs for approval.

Obtain explicit approval for each terminal command, one at a time. Plan approval does not waive command approvals. Do not fetch, install software, change security settings or access a remote to fill gaps. Do not use MCP servers, hooks or plugins.

## 2. Implement on the approved local branches

- **Shared repo:** extract, do not rewrite, the reusable Python rendering code. Keep its approved icons, styles for layers and arrows, flow conventions and a minimal generic example together. Preserve the existing output format. Do not move private product names, topology or diagrams into the shared example.
- **One shared skill:** add or reuse `skills/architecture-diagrams/SKILL.md` (adapt to the verified layout). Explain how to select or create a product definition, use flow conventions and reference diagrams, run the verified Python command, locate its output and check it. Keep visual defaults in code. Do not migrate unrelated skills or introduce a new rendering framework.
- **Both products:** add or reuse the shared repo as a Git submodule at a consistent local path where possible. Pin the **same exact shared commit**. If the shared repo changed, commit and check it locally before recording the two product gitlinks. Use the approved portable URL in `.gitmodules`, never a workstation path, credential or `file://` URL.
- **Source product:** keep its product-specific definitions and preserve its existing entry point where practical. Remove duplicated drawing code only after the migrated diagram matches the approved reference.
- **Second product:** use the simplest source diagram as the example of *how* to draw; use the second product's own docs, code and existing diagram for *what* to draw. Generate its platform diagram. Each product must render without the other product's checkout beside it.
- **Agent entry point:** minimally extend `.github/copilot-instructions.md` in each product. Preserve other instructions. Point to the actual shared `SKILL.md` using a path relative to the product root. Cover both operations: **create** a uniquely named definition/output without overwriting anything; **update** only the selected definition and regenerate its existing output. Use the shared Python renderer. If the guide or generator is missing, stop and report the path instead of improvising a new renderer.

Document the working render command in each product. Track generated images only where the product normally tracks them. Keep this pilot to diagrams; do not change pipelines or deploy anything.

## 3. Verify, commit locally, then stop

- Run the documented Python command without AI in each product. Compare the source diagram before/after in the same environment: check icons, layers, connections and layout, not just the exit code. Distinguish harmless metadata differences from visual changes; report anything not verified.
- In disposable local test directories, exercise create and update. Check that create preserves existing diagrams, update affects only its target, and neither operation changes the submodule. Run relevant existing tests. Keep temporary test diagrams off the feature branches.
- Before each local commit, inspect status and the staged diff. Stage only intended files. Keep behavior, tests and docs together in as many reviewable commits as needed on the **same branch**. Do not rewrite history, bypass hooks, or discard unrelated work to meet a commit count.
- Verify `git ls-tree HEAD -- <submodule-path>` in each product records the intended shared SHA. If that SHA exists only locally, give a local-only test setup using the authorized checkout; do not publish early or commit machine-specific URLs as a workaround.

Hand off a table: **repo | base | local feature branch | tested HEAD SHA | included commits | pinned shared SHA**. List exact reproduction commands, before/after output paths, checks run and their actual results. Mark the operator's manual tests **pending** and stop. No push, remote branch, PR/MR (even a draft), merge, tag or deployment is authorized by this prompt.

## Manual acceptance and later publication

Give the operator two requests to try in **each** disposable product checkout, in a fresh Copilot chat with only that product open. Do not name the skill or generator in these requests:

1. “Create a new diagram named `diagram-smoke-test` with an API connected to a data store. Leave existing diagrams untouched. Do not commit.”
2. “Update `diagram-smoke-test`: insert a worker between the API and the store. Keep the same style and update the same diagram. Do not commit.”

The operator should compare outputs across products, check the changed files and rerun the Python command without AI. Automated checks are not the operator's acceptance.

**Publication requires a separate, later user message.** It must confirm the operator's own manual tests and authorize the specific remotes, session, feature branches at the tested HEAD SHAs and target branches. This paragraph is not approval. After that message only: verify the branch tips and gitlinks are unchanged; if anything differs, stop for revalidation. If the shared repo changed, publish its approved branch and open or reuse its PR/MR first. Confirm the exact pinned SHA is retrievable from its canonical remote before publishing either product branch. Open or reuse **one PR/MR per changed repo**, covering all commits on that branch. Link the dependency and report the request URLs. Do not merge, auto-merge, force-push or deploy.
