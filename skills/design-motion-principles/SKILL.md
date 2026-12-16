---
name: design-motion-principles
description: "Trigger: create or audit web dashboard motion, interruptible navigation, chart transitions, hover, focus and reduced motion."
license: MIT
metadata:
  author: "Kyle Zantos (offline dashboard adaptation)"
  version: "4a9ca87-dashboard.1"
---

# Design Motion Principles — dashboard edition

## Activation Contract

Use for motion design and review. For dashboards, prioritize Emil Kowalski's restraint and Jakub Krehel's subtle polish. Choose creation or audit from the request; do not implement an audit.

## Hard Rules

The data is available immediately. Never count through fictional balances or enlarge a bar for hover. Respect reduced motion, keyboard input and interrupted transitions. Keep essential actions independent of animation completion.

## Decision Gates

- Frequent action or keyboard input: immediate feedback.
- Comparison changing: move related marks together only if they still represent the same quantities.
- Occasional disclosure: reveal close to its trigger. Avoid decorative movement across the page.

## Execution Steps

1. Identify what changed and the visual cue that explains it. Prefer a static state if that communicates just as well.
2. Use the [interaction recipes](references/interactions.md) with existing application primitives. Prefer interruptible transitions over queued effects.
3. Verify a quick reversal, one-click arrival at the actual destination, focus placement and reduced motion. Keep exact values and the selected state readable throughout.

## Output Contract

Explain which cues move, which remain instant and why. In audit mode, return prioritized findings with reproducible checks, not a generated report or external demo.

## References

[Interaction recipes](references/interactions.md) · [License](LICENSE.txt)
