---
name: impeccable
description: "Trigger: design or critique an operational dashboard. Make the primary decision, active filters and exceptions easy to find."
license: Apache-2.0
metadata:
  author: "Paul Bakaus (offline dashboard adaptation)"
  version: "4.13.1-dashboard.1"
---

# Impeccable — Operate

## Activation Contract

Use for analytical screens and recurring work. Read [Operate](references/operate.md) before the first layout pass.

## Hard Rules

Keep the application's established controls and units. Do not run the upstream engine, fetch assets or create project configuration. Treat synthetic and live data differently.

## Decision Gates

- If the task is comparison, place related values on one scale with an explicit baseline.
- If it is investigation, surface a meaningful exception and the shortest route to the records behind it.
- For an existing screen, identify what already works before proposing a change.

## Execution Steps

1. State who uses the report, what decision they make and which data establishes the answer.
2. Sketch the reading order. Keep the period, scope and primary comparison in view together. Defer secondary controls without hiding active filters.
3. Remove decoration that competes with data. Reserve emphasis for the selected state or meaningful exception; never rely on hue alone.
4. Check the same task with a long label, one row, no results and missing values. Give users a way back without losing context.

## Output Contract

Show the primary decision and how to verify it. For a critique, rank issues by task impact; do not edit unless asked.

## References

[Operate mode](references/operate.md) · [Attribution and changes](NOTICE.md) · [License](LICENSE.txt)
