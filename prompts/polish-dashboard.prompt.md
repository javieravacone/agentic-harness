---
agent: 'agent'
description: 'Polish a working dashboard in place. Fix cramped text, uneven spacing, weak typography and inconsistent corners without rebuilding the app or changing its data.'
---

# Polish the existing dashboard, without rebuilding it

<!-- Problem: The report works, but text touches panel edges, spacing changes from row to row and unrelated corner radii make it hard to see what belongs together. -->

The dashboard already works. **Fix the rendered interface, not the business logic.** Start from the existing screen, identify why it looks cramped, make a small set of consistent visual corrections and verify the result. Do not replace the screen with a new template or stop at a list of recommendations.

Scope: ${input:screen:Local dashboard route or component, for example the expense overview and its detail view}

If pasted without substitution, use the dashboard currently under discussion. Work offline in the authorized workspace. If the target is ambiguous, ask for its local route or component, not a screenshot. Use approved local tools and synthetic data only. Respect local edit and command approval rules. No downloads, new dependencies, third-party assets, real records, screenshot transfers, commits or publishing.

## Route each problem to the right local skill

Read the repository instructions first. For each applicable row below, load the actual `.github/skills/<name>/SKILL.md` in the work repository or `skills/<name>/SKILL.md` in this harness **before making that decision**. Resolve supporting files relative to that skill. Prefer project-local instructions. Do not just list the skill names, load unrelated skills or follow links to online tools.

| When | Skill and local reference | Decision to make |
| --- | --- | --- |
| Text touches panel edges, conflicting gutters, awkward wrapping | `better-layout` → `grouping-and-alignment.md`, `spacing-and-adaptivity.md` | Decide which container owns each inset, gap, alignment edge and responsive change. |
| Labels, figures or units look crowded, clipped or equally prominent | `better-typography` → `spacing-and-sizing.md`, `wrapping-and-punctuation.md` | Choose the type scale, line height, wrapping and numeric alignment. |
| Corners, controls, icons or shadows look inconsistent | `better-ui` → `surfaces.md` | Set a radius hierarchy, check nested corners and align controls optically. |
| An operational report hides the main exception or its scope | `impeccable` → `references/operate.md` | Restore the reading order and emphasis without hiding information. |
| The screen mixes several incompatible visual styles | `frontend-design` | Reconcile the screen with one approved local visual direction. Do not rebrand it. |
| Hover, expansion or transitions move the layout or obscure data | `design-motion-principles` → `references/interactions.md` | Remove unnecessary movement; check keyboard, interruption and reduced motion. Skip this for static spacing fixes. |
| Before handoff, for every pass | `ui-ux-pro-max` → `references/quick-reference.md` | Check contrast, input modes, chart readability, overflow and unchanged results. |

For the reported spacing, type and corner problems, start with **better-layout → better-typography → better-ui**, then verify with **ui-ux-pro-max**. Use the conditional rows only where observed. If a required local file is unavailable, name it and use the corresponding instructions below where local policy permits. Never install a skill or claim you read a missing file.

## 1. Find the cause before fixing the symptoms

Inspect the page shell, one summary, a filter, a chart and a dense row. Find a well-designed sibling screen or the existing style tokens. Identify the components and **winning styles** with `path:line` evidence. Preserve the typeface, palette, information order, chart scales, controls, accessible names, routes, filters, totals and interactions.

If a local browser is available, compare the same state at desktop and phone widths. Measure the distance from the **inside of the border to the first and last visible content**, not just the margin between boxes. Check the actual rendered wrapper, not just the component declaration. Look for:

- Padding applied to an outer wrapper while the visible background or border belongs to a child.
- A reset, shorthand, inline style, generated wrapper or narrow-screen rule overriding the intended inset.
- `width: 100%` plus padding, a fixed height, a grid child that cannot shrink, or negative margins pushing content into a corner.
- Vertical gaps counted twice because the parent supplies a gap and the next heading adds a margin.
- Default component radii and type sizes mixed with custom styles on the same page.

State the highest-impact problems briefly, then **implement the fixes** within the authorized scope. Start with the common container or local component variant, not one-off offsets on every label. If browser access is unavailable, distinguish code evidence from visual hypotheses; do not invent measurements.

## 2. Establish a small set of spacing rules

Follow the local design system. Where it is missing or inconsistent, use the following starting values in CSS pixels or equivalent relative units. Adjust for the actual font and content. These are not instructions to increase every gap.

| Location | Desktop | Narrow screen |
| --- | --- | --- |
| Page gutter on each side | `clamp(16px, 4vw, 64px)` within a centered 1440px shell | 16px |
| Between main sections | 20–24px | 16px |
| Inside a white panel, all four edges | 24px | 16px |
| Between a heading and its chart or table | 16–20px | 12–16px |
| Label to its own value or input | 4–8px | 4–8px |
| Between independent controls | 12–16px | 8–12px, then wrap |
| Table cell padding | 10–12px vertical, 12–16px horizontal | 10px vertical, 8–12px horizontal |
| Button or select | 12–16px horizontal inset, at least 40px high | At least 44px high for touch |

**One owner per edge.** The page sets the outer gutter. The panel sets its inner padding. A stack sets sibling gaps. Text should not supply layout with spaces, empty lines or individual left margins. Keep gaps *between* groups about twice those *within* a group. Do not double-pad a table already inside a padded panel.

```text
Cramped                                 Corrected: edges and hierarchy
┌──────────────────────────┐            ┌──────────────────────────────────┐
│Actual cost               │            │                                  │
│243,100                   │            │   Actual cost                    │
│CHF · Year to date        │            │   243,100                        │
└──────────────────────────┘            │   CHF · Year to date             │
                                        │                                  │
                                        └──────────────────────────────────┘
```

The sketch shows alignment, not literal blank rows. At 390px with 16px page gutters, a panel is 358px wide. With a 1px border and 16px padding on both sides, **324px** remain. Two equal columns with a 12px gap have **156px each**. If the real amount or label does not fit, change the layout before reducing type.

## 3. Correct the visual hierarchy

**Typography**

- Use one local sans-serif family. For the light expense report: page title 30–46px, medium weight; section title 22–25px semibold; primary amount 28–48px medium; body and controls 15–16px; secondary labels 13–14px. Keep the number more prominent than its label, and the label more prominent than its caption.
- Start with line-height 1.1–1.2 for large numbers and headings, 1.4–1.55 for body text. Give descenders and accents room. Do not vertically center text with an arbitrary line-height equal to a fixed box height. Avoid aggressive negative tracking, tiny gray labels or bold text everywhere.
- Align labels left and comparable amounts right. Use tabular numerals, consistent separators and signs, and keep units visible. Allow long descriptions to wrap. Keep one amount together; never clip its sign, last digit or currency. Reserve space for select indicators and clear buttons.

**Corners, borders and color**

- Use a small radius scale: main surfaces 18–22px, inset groups 12–16px, inputs and buttons 8–10px, small bars 3–5px. Reserve a full pill for an intentional chip or filter. Do not round every table row or put a card inside every card.
- For nested filled surfaces sharing a corner, start with **inner radius = outer radius − border − inset**. Example: 22px outer, 1px border, 7px inset → 14px inner. Check by eye for an even band around the corners. Keep text out of the curved area with real padding. Never hide a focus ring to fake a clean corner.
- For the light expense theme, use canvas `#f1f2f4`, white surfaces, ink `#14171c`, muted `#535c68`, line `#e2e4e8`, active blue `#194ee8` and selected fill `#eff4ff` if no equivalent tokens exist. Keep financial colors meaningful. Use one subtle shadow such as `0 2px 4px #192b4410` on major surfaces only. No decorative gradients, glass panels, extra badges or new icons.

**Apply the rules to the whole reading path**

1. Align the header, title, filters, summaries and major surfaces to the same outer edges. Align the bottoms of controls with different label lengths. Keep enough space between the last filter and the next panel.
2. In a metric strip, align label, amount and caption baselines across columns. Give the highlighted metric its own inset. Keep the strip visually continuous. On the expense overview, remove repeated diagonal link arrows. Use one quiet new-tab note if relevant, underline actionable labels on hover and focus, and preserve functional disclosure chevrons.
3. Give the chart title, legend, plot and axis labels separate space. Protect the first and last tick, value labels and tooltips. Correct the plot's inner margins if its renderer clips text; adding more padding to the outside cannot fix that. Never stretch marks on hover.
4. Align the table heading, first visible cell and last amount with the panel's content edges. Keep headers, values and totals on the same column tracks. Indent expanded rows by one deliberate step. Keep action icons centered and visually lighter than the data.
5. On narrow screens wrap controls, stack secondary panels and simplify visible columns without losing access to the hidden fields. Allow horizontal scrolling only inside genuinely wide data regions. Do not hide page overflow, scale the entire dashboard down or truncate data to make a check pass.

Keep changes local and maintainable. Reuse spacing and radius tokens. If missing, define a small set scoped to the dashboard. Avoid global resets, generated class names, accumulating overrides, blanket `!important` and unrelated refactoring.

## 4. Verify the result, not just the stylesheet

Check the same data before and after at **1440, 1024, 768, 390 and 320px**, and at 200% zoom where available. Use long labels, a negative amount, a large total, an empty result and an expanded record. Make one final corrective pass for any observed regression.

- No text touches the border, corner, icon or next column. Verify top, bottom, first and last cells, not only the middle. Intended shared edges line up to within about 2px at normal zoom.
- No page-wide horizontal scroll, clipped focus, overlapping labels, obscured sticky headings or jumping widths on hover. Both hover and keyboard focus make links recognizable. Touch users can reach the same actions. Preserve reduced motion.
- Check text contrast (4.5:1 for normal text, 3:1 for large text) and visible control boundaries. Never rely on color alone for an exception.
- Exercise a filter, a chart selection, an expanded row and a detail link where present. Confirm that the same inputs still produce the same totals, records, destinations and keyboard order.

Return a short **before → after** table for panel insets, section gaps, typography and radii. Columns: **component (`path:line`) | observed problem | skill and rule applied | before → after | verification**. Tie each skill you used to a concrete change or check. Distinguish measurements from code-only evidence. List missing skills, unverified states and the exact local check needed. Do not claim a visual pass from a successful build alone.
