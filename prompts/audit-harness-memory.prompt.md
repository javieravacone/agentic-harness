---
agent: 'agent'
description: 'Audit the active harness, adapt selected pstack practices, and wire up private failure capture for a weekly learning loop.'
---

# Audit the harness and set up failure capture

Run this inside the authorized work environment. If prompt files are unsupported, paste from this heading. Target: ${input:repos:Authorized work repositories or local paths}. Supply the [failure-journal contract](references/failure-journal.md) from the approved catalog if chat cannot read the link. The catalog is never the destination for real incidents.

## First pass: inspect, do not edit

Trace one representative task from its accepted requirement to the actual diff. Inspect each repository separately: its OpenSpec/ODD workflow, active orchestrator, domain owners, scoped instructions, skills, and executable checks. Include the assets already created by teammates. Cite actual paths/symbols and traces. A catalog entry, an installed file, an invocation, and a demonstrated effect are four different claims.

For each meaningful decision, identify its current owner, evidence, and gap. Answer:

1. Where does the agent learn both the **requested change** and **what must stay unchanged**? Does a local ODD task, skill, or review comment silently add requirements?
2. Before introducing a function, can it cite a canonical implementation and a real caller, and explain whether the input/output, errors and architectural layer fit? A merged PR can be an exception, not a convention.
3. Which control catches a green but unnecessarily large or wrong-layer production diff? Tests and fixtures do not count as production noise. Show an example or mark the risk unverified.
4. Who currently notices and records mistakes? Find the existing OpenSpec handoff and any approved incident store before proposing another. Identify capture gaps, not hypothetical agents to create.

## Keep three kinds of knowledge separate

- **This task:** the accepted issue/OpenSpec owns intent, non-goals and behavior to preserve. ODD records progress, evidence and unresolved decisions; it is not a second product specification.
- **Repository precedent:** use current code for *how* and cited decision history for *why*. Retrieve only what the next decision needs. Pass the owner the criterion, protected behavior, reusable symbol/caller, edit scope and missing proof.
- **Durable learning:** log observations as they happen, without turning them into permanent instructions. Prefer a clearer API, a narrowly defined structural check, or a behavioral regression test. Use standing prose for reviewed judgment calls; one correction does not establish a universal rule.

Borrow scoped retrieval from [recall](https://github.com/cursor/plugins/blob/aaeb0ea3a0584995aa8f55ce44c6c5259414b896/pstack/skills/recall/SKILL.md), decision reconstruction from [why](https://github.com/cursor/plugins/blob/aaeb0ea3a0584995aa8f55ce44c6c5259414b896/pstack/skills/why/SKILL.md), and reviewed learning from [reflect](https://github.com/cursor/plugins/blob/aaeb0ea3a0584995aa8f55ce44c6c5259414b896/pstack/skills/reflect/SKILL.md) and [correct](https://github.com/cursor/plugins/blob/aaeb0ea3a0584995aa8f55ce44c6c5259414b896/pstack/skills/correct/SKILL.md). These are provenance links, not commands. In particular, `correct` calls for repo changes; analyzing failures does not authorize them. For each candidate choose **reuse / adapt / import / skip**, citing the teammate asset it complements or duplicates. Any import requires explicit approval of source revision, license, tools, side effects and destination. Do not install a plugin wholesale or assume a Cursor/Claude adapter works in Copilot.

Preserve required dbt/Dagster specialist routing before domain writes. Keep feature, refactor and performance goals distinct. Favor the smallest readable production change that meets the contract, not the fewest lines. Do not rename, relocate, generalize, optimize or add fallback paths without a demonstrated need; preserve legitimate validation.

## One-time activation, then unattended capture within that authority

1. Propose at most three changes: `observed failure | existing owner | smallest intervention | exact paths | test and rollback`. Include **one internal journal location per approved scope**, its writer, readers and retention rules. If retrospective findings are not available, leave incident-specific changes pending. The capture setup can proceed independently.
2. Wait for approval of the exact harness edits and journal-only write scope. Then install the contract in an approved internal location and put a short reference in an **actually loaded orchestrator instruction**, not just another manual prompt. Reuse an existing capture flow if it already meets the contract. The following is the standing behavior to wire in, with real internal locators replacing the brackets:

   > At a user correction, substantive review finding, failed required check, unintended edit or material verification gap, record the observed episode in [private journal] using [local failure-journal contract] before further edits. Do not wait for a request to remember it. Workers return candidates; the orchestrator owns deduplication and persistence. At handoff report recorded IDs or NOT RECORDED. Do not change standing rules in response to one entry.

3. Prove capture in a fresh authorized disposable task **without reminding the agent to log**. Trigger one synthetic correction, present the same evidence twice, then supply resolution evidence. Read back one occurrence ID with a follow-up, not three failures. Check a write-denied case without changing permissions: it must surface **NOT RECORDED**, not claim success. Report which entry points were tested; instructions are not an enforceable observer of all sessions.
4. After the [PR retrospective](feature-pr-retrospective.prompt.md), revisit the original plan. Apply only explicitly approved harness changes and replay the same task/snapshot against old and new behavior where feasible. Check correct reuse, preserved UI behavior, layer placement, unjustified production hunks and human corrections. Propose product or CI changes separately. Leave unperformed checks **NOT VERIFIED**.

Do not mine other people's histories, transfer internal material, change access controls, enable hooks/cloud jobs, commit or push. Respect native approvals; request approval for each terminal command separately. Hand off the resolved **internal** journal locator and the [weekly prompt](weekly-harness-improvement.prompt.md).
