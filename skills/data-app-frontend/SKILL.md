---
name: data-app-frontend
description: "Trigger: review or refine an existing data-app table, filter, form, or upload state. Reuse local components and verify accessible feedback."
license: Apache-2.0
metadata:
  author: javieravacone
  version: "1.0"
---

# Data app frontend

Text-only adaptation of Anthropic frontend-design and Impeccable; see [credits and changes](NOTICE.md).

## Activation Contract

Use for one named interaction in an existing data application. Do not use for a new brand, a global redesign, or a backend change.

## Hard Rules

- The repository's design system wins. Cite a comparable screen, reusable component or widget, and existing tokens by path and symbol before proposing a change. If there is no precedent, say so.
- Keep data meaning, keyboard order, public behavior and unrelated UI intact. No new palette, fonts, packages, plugins, scripts, remote assets or injected JavaScript. Do not capture or transfer application data or screenshots by default.
- Propose the smallest visible improvement first. Wait for approval before editing; keep implementation within that interaction. Never invent progress or success the application cannot observe.

## Decision Gates

- Is the problem comparison, navigation or feedback? Use [operational UI](references/operate.md).
- Does movement explain a user's action better than static feedback? Consult [motion](references/animate.md); otherwise keep the transition static.
- Would the fix need backend, shared-theme or dependency changes? Stop and report the boundary instead of expanding the diff.

## Execution Steps

1. Trace the actual frontend and its existing states. Prefer native Reflex components or Streamlit widgets only if they are used here.
2. Show the current problem, the local precedent, a small proposed layout or state change, and its acceptance check.
3. After approval, exercise the affected path with synthetic data in the approved local environment. Check keyboard focus, status feedback and reduced motion. If UI access is unavailable, give the exact human check instead of claiming success.

## Output Contract

Return the cited precedent, proposal or scoped diff, expected versus observed behavior, and any unverified checks. A screenshot alone is not proof of keyboard or reduced-motion behavior.

## References

- [Upload pilot and checks](references/upload-pilot.md)
- [Package license](LICENSE.txt)
