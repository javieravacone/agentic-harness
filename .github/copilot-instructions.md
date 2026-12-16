## Web dashboards

Apply this section only when creating, refining or reviewing a web dashboard. For an existing report, preserve working behavior, the design system and approved visual choices. A motion-only request is not a redesign.

Before working, read the relevant `SKILL.md` files under `.github/skills/<name>/` or, in this harness, `skills/<name>/`. Use all seven across a new dashboard; for a targeted change use only the matching steps. If a skill is missing, name it rather than fetching tools or claiming it ran.

1. **Direction — `frontend-design` + `impeccable`.** Identify the user's decision and the comparison that answers it. Sketch the reading order with real field names and synthetic values. Choose one visual focal point rather than a row of interchangeable KPI cards.
2. **Composition — `better-layout` + `better-typography`.** Keep period and scope near the title. For trends, lead with a broad chart, place the current summary beside it, then show one actionable finding and the supporting table. Stack in reading order on mobile. Align amounts, use tabular figures and keep units visible.
3. **Interaction — `better-ui` + `design-motion-principles`.** Use a restrained accent and consistent surfaces. Make hover, focus and persistent selection distinct. Reveal exact values on focus or tap. Keep motion brief and interruptible; keyboard and reduced-motion paths are immediate. Never animate through invented values.
4. **Verification — `ui-ux-pro-max`.** Reconcile chart, table and summary after filtering. Keep missing values distinct from zero. Check narrow and wide layouts, rapid changes, one-click section arrival, Back, drilldown, keyboard and reduced motion. Report observed results and anything not exercised.

In this harness, use `examples/admin-expenses-reflex/` as a worked example, not a required framework, palette or financial model. In another repository use its local components. Treat mentions of other upstream skills as optional; use the local UX checklist for accessibility. Never add external tools or capture client data. Terminal commands require explicit approval.
