---
name: ui-ux-pro-max
description: "Trigger: review dashboard UX, chart accessibility, mobile layout, feedback and edge cases using the offline design checklist."
license: MIT
metadata:
  author: "Next Level Builder (offline dashboard adaptation)"
  version: "a3cceff-dashboard.1"
---

# UI UX Pro Max — dashboard checks

## Activation Contract

For a web report, read the relevant sections of the [rule set](references/quick-reference.md). Start with accessibility, navigation and charts. This edition replaces the upstream search and preview scripts with a local reference.

## Hard Rules

Use the existing visual system. Do not load remote fonts, run generators, install packages or copy client data into a prompt. Do not infer accessibility from a screenshot.

## Decision Gates

- For touch, provide a way to reveal exact values without hover.
- For keyboard, check logical order, visible focus and the destination after expansion or navigation.
- For dense data, prioritize units, scope and comparison over ornamental charts.

## Execution Steps

1. Match a chart to the question. Verify its scale, legend and text or table alternative.
2. Compare displayed values against the same filtered dataset. Distinguish zero, missing, loading, empty and error states where applicable.
3. Trace one complete journey from a changed filter to detail and back. Include long labels, narrow widths and a second input before an animation finishes.
4. Check for clipped focus indicators, hidden actions, misleading color and horizontal page overflow.

## Output Contract

Report reproduction steps and evidence, highest-impact issue first. Separate checks actually run from checks that still require a browser.

## References

[Local UX checklist](references/quick-reference.md) · [License](LICENSE.txt)
