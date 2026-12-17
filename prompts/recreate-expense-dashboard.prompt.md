---
agent: 'agent'
description: 'Rebuild the administrative expenses dashboard on an isolated workstation from a visual specification, wireframes and synthetic figures. No original files or screenshots required.'
---

# Recreate the administrative expenses dashboard offline

<!-- Problem: A finance analyst on an isolated workstation needs to reproduce a report without the original application. A generic dashboard hides the distinction between an annual shortfall and a year-to-date variance. -->

Build a working, responsive report, not a picture or a design proposal. A reader should spot the **Cloud services** shortfall, trace it to a department and cost centre, and inspect the supporting invoices without losing the overview. Use English labels as written below.

Target: ${input:target:Approved local dashboard directory, or current workspace}

If pasted into chat with the placeholder intact, use the current authorized workspace. **This file is the complete reference.** Do not request screenshots, access the network, install packages, fetch fonts or use real financial data. Inspect the local UI conventions first. Reuse the approved stack and controls; the reference uses Python and Reflex. If starting from an empty directory without a prepared stack, use self-contained HTML, CSS, JavaScript and inline SVG. Keep all assets local. Respect local permissions for edits and terminal commands. Do not publish anything.

## Use the local dashboard skills at the right stage

Read the project instructions first. For this full build, use all seven dashboard skills across the following stages. Before each stage read the relevant `.github/skills/<name>/SKILL.md` in the work repository or `skills/<name>/SKILL.md` in this harness. Resolve references inside the corresponding skill folder. If a skill is unavailable, name it, use the embedded specification where permitted and do not claim the skill ran. Never fetch missing resources.

1. **Direction:** `frontend-design` sets the light financial-report style; `impeccable` with `references/operate.md` anchors the reading order to the shortfall and its cause. Use the sketches below, not a new theme.
2. **Composition:** `better-layout` with `grouping-and-alignment.md` sets gutters, shared edges and responsive grids. `better-typography` with `spacing-and-sizing.md` sets hierarchy, tabular figures, line heights and legible captions.
3. **Interaction:** `better-ui` with `surfaces.md` checks nested corners, controls and focus cues. `design-motion-principles` with `references/interactions.md` controls chart changes, disclosures and immediate keyboard behavior.
4. **Verification:** `ui-ux-pro-max` with `references/quick-reference.md` checks the complete journey at wide and narrow widths, including input modes, contrast, empty states and chart alternatives.

## 1. Establish the visual language

Think of a financial statement with interactive marks. Let the figures, not the interface, carry the contrast. Use a light canvas, generous horizontal space and a small number of white surfaces. No sidebar, dark masthead, hero, decorative illustrations, chat bar, AI commentary, floating actions or separate card for every number.

| Element | Specification |
| --- | --- |
| Canvas and panels | Canvas `#f1f2f4`, paper `#ffffff`, ink `#14171c`, secondary text `#535c68`, dividers `#dce0e5`. |
| Meaning | Actual `#194ee8`; open commitments `#e5a43c` with fine diagonal white hatching, text `#95600c`; shortfall `#a43928` plus a signed amount and label. |
| Interaction | Selected fill `#eff4ff`, positive balance bars `#7296f4`, focus `#1646bd`. Do not use green for every positive number. A positive expense variance is an overspend. |
| Type | Segoe UI, Helvetica Neue, Arial, sans-serif, in that order. Base 16px/1.5. Tabular figures. Main title `clamp(1.9rem, 3.1vw, 2.85rem)`, weight 480, tracking `-.035em`. Section headings 24–25px. Labels 15–16px semibold; secondary text 13–14px. Sentence case. |
| Geometry | Border-box. Center the header and main content in the same 1440px maximum width, including side gutters `clamp(16px, 4vw, 64px)`. At 1440px, align the left and right edges near x=58 and x=1382. |
| Surfaces | White, 1px `#e2e4e8` border, 22px radius, `0 2px 4px #192b4410` shadow, 16–26px padding. About 20px between panels. Rows have fine rules, not individual shadows. |
| Controls | White native selects with a thin gray outline, 9px radius, 40px minimum height. Small bold label above each. Segmented controls use a `#e2e5ea` tray, 4px inset, a white raised active segment and muted inactive text. |

## 2. Build the overview first

Desktop composition at **1440 × 960**. Brackets indicate controls, not literal text. The first screen should reach several expense rows.

```text
 blue mark  Cost reporting             [Overview]   Breakdown   Method               Synthetic data

 Administrative expenses                                                             Through period
 Fiscal year 2026/27 · Closed-period report                                            [June 2026    v]
 [Report filters +]   Original + transfers

 ┌────────────────────────────────────────────────────────────────────────────────────────────────────┐
 │ Annual budget           Actual cost              Committed cost           Available budget         │
 │ 725,000                 243,100                  24,300                   457,600                  │
 │ CHF · Full fiscal year  CHF · Year to date       CHF · Open at close      CHF · After commitments  │
 └────────────────────────────────────────────────────────────────────────────────────────────────────┘
 [ Spending trajectory | Budget availability ]                         Expense details open in a new tab.

 ┌────────────────────────────────────────────────────────────────────────────────────────────────────┐
 │ Budget availability                                   CHF · Annual plan less actual and open costs │
 │ Category                 ■ Actual   ▧ Open   │ Annual budget                         Available CHF │
 │ Cloud services           ████████████│▧·····································          −4,300       │
 │                          73,100 actual · 10,500 open · 79,300 plan                     Shortfall   │
 │ Software                 ███████████▧········│······························           52,300      │
 │ …                                                                                                  │
 └────────────────────────────────────────────────────────────────────────────────────────────────────┘
 Expense breakdown                                                                     [Group by    v]
 How are these figures calculated?
```

1. **Header.** Sticky, canvas colored, about 68px tall. Draw a tiny blue stepped mark with simple rectangles. Center the three section links; the current section is a near-black rounded rectangle with white text. Scroll to the actual section below the header, update the active link on scroll and support Back.
2. **Scope.** Title starts near y=85. Put the period control on the right. Under the subtitle place an outlined pill, **Report filters +**, and the active scope in muted text. Expand inline to Department, Cost centre, Budget basis and Reset filters. Show only closed periods, newest first. Changing a department preserves a compatible centre and clears an incompatible one.
3. **Totals.** One continuous white strip at approximately y=232–403. Four equal left-aligned links; no vertical dividers or icons. Each has a label, a 28–48px number at weight 500 and the smaller CHF caption. Use ink, blue, ochre, ink respectively. Only Available budget has a pale blue inset with 16px corners and a 7px gutter.
4. **Navigation cues.** No diagonal new-tab arrows anywhere on the overview, including figures, row labels and **View detail**. Show **Expense details open in a new tab.** exactly once, muted, right-aligned beside the chart switch at y≈423. Underline the focused or hovered label, lightly tint the active area and show a 3px focus outline with 2px offset. Preserve functional disclosure chevrons. Do not make the user hover to discover the monthly control.
5. **Chart switch.** Default to **Budget availability**. Switch only the chart area, keeping totals, filters and breakdown in place. The white chart panel starts at y≈485.

### Budget availability

Use a three-column grid `1fr 2.6fr 1fr`, 19px gaps. Bold group name on the left, stacked track and caption in the middle, right-aligned balance on the right. Rows are about 81px high. Sort by actual plus open, descending.

| Category | Actual YTD | Open at close | Annual plan | Available CHF |
| --- | ---: | ---: | ---: | ---: |
| Cloud services | 73,100 | 10,500 | 79,300 | −4,300 |
| Software | 65,500 | 5,200 | 123,000 | 52,300 |
| Premises | 63,200 | 2,450 | 304,200 | 238,550 |
| Professional services | 27,800 | 6,150 | 147,500 | 113,550 |
| Staff development | 13,500 | 0 | 71,000 | 57,500 |

- Use **one shared scale**: the largest annual plan or actual-plus-open across the visible rows. For June this is 304,200. On an 18px `#f3f5f9` track, draw actual from zero, append the striped commitment and place a black 2px vertical tick at the plan. The tick extends 4px above and below. Never normalize each row independently or cap the fill at the plan. The Cloud services tick falls **inside the amber part**.
- Beneath each bar show linked actual, open and plan figures in muted text. Next to the available amount draw a separate thin diverging bar measured from a central hairline; use the largest absolute balance as the common half-scale. Blue to the right, red to the left. For a deficit show the amount and **Shortfall** in red. Below the rows: “Negative availability means the plan is exceeded.”

### Spending trajectory

Replace the board with two white panels, widths **1.85:1**, gap 16px. Left: **Spending trajectory**, subtitle “Cumulative spending at each fiscal close · CHF”, a compact legend and three vertical blue striped bars on faint quarter gridlines. Use a 160px plotting area, exact labels and a short dark horizontal budget mark per month.

| Fiscal close | April | May | June |
| --- | ---: | ---: | ---: |
| Cumulative actual | 74,400 | 155,300 | 243,100 |
| Cumulative budget | 80,500 | 165,000 | 245,500 |

Hover, focus or tap a month to show one white inspector with budget and variance. Escape hides it without moving focus; tapping elsewhere dismisses it. Below, a pale blue strip reads **Largest overspend** · **Cloud services · CHF +9,600** with the text link **View detail** aligned right. The right panel reads **Actual expenditure**, CHF 243,100, **CHF 2,400 under budget**, then Budget YTD 245,500 and Open commitments 24,300.

### Breakdown and method

Use a full-width white **Expense breakdown** panel. Put “Use the chevron to see monthly activity.” below the heading and **Group by** (Category, Cost centre, Account) on the right. Show a compact legend and a table sorted by descending variance. Columns: group, Actual vs budget (about 29% of table width), Budget YTD, Actual YTD, Variance, Open commitments. Use blue horizontal bars with dark budget ticks, right-aligned numbers, signed variance with a smaller percentage note, red overspends and a tinted Total row.

The chevron expands a pale panel directly below the row with **monthly** figures, not cumulative values, and **Accounts in this group (YTD)**. Clicking a group name opens actual cost instead. End with a collapsed **How are these figures calculated?** section explaining scope, budget basis, actuals, variance and closing commitments in a readable column.

## 3. Build the two detail layouts

Use real links to independent tabs with `target="_blank"` and `rel="noopener noreferrer"`. Every linked amount opens **that measure**, not a generic actual-cost view. Carry period, basis, grouping and organizational scope. Reuse the sticky header with **← Expense overview** on the left, section navigation centered, and **Synthetic data** on the right. The overview must not change when an investigation is filtered.

### A. Annual plan, availability, YTD budget or variance

```text
 ← Expense overview                [Summary]   Compare   Allocations          Synthetic data
 Cloud services
 June 2026 · Original + transfers
 ┌───────────────────────────────────────┬───────────────────────────────────┐
 │ Available budget                      │ Annual budget              79,300 │
 │ CHF −4,300                            │ Actual cost                73,100 │
 │ Open commitments exceed the           │ Before commitments          6,200 │
 │ remaining CHF 6,200 by CHF 4,300.     │ Committed cost             10,500 │
 │                                       │ Available budget           −4,300 │
 │ ███████████████████████████████│▧▧▧   │ Budget YTD                 63,500 │
 │                                       │ Variance YTD               +9,600 │
 └───────────────────────────────────────┴───────────────────────────────────┘
 Departments and cost centres
 Allocation details · CHF
```

One panel, two equal columns separated by 6% whitespace, not a visible vertical rule. Put the selected measure, large amount, plain-language explanation and a 36px stacked bar on the left. Align the seven figures on the right with a pale highlight on the selected row. For other measures change the focal amount, explanation and highlight together.

Below, use a comparison grid `1.7fr 1fr 1fr 1fr 1fr`: organizational unit, annual plan, actual, committed, available. Keep figures aligned on expansion; add thin blue actual bars. Expand departments to indented centres. Technology / Platforms contributes 64,700 actual and −4,000 available. Operations contributes 8,400 and −300: Workplace −350, Procurement +50. Follow with account allocations.

### B. Actual cost or committed cost

```text
 ← Expense overview                     [Charts]   Compare   Records          Synthetic data
 Cloud services                                             [Actual cost | Committed cost]
 June 2026 · Original + transfers
 [Department]   [Cost centre]   [Category]   [Account]                         Clear filters
 [Cloud services ×]
 ┌─────────────────────────────────────────────────────────────────────────────────────────┐
 │ Actual year to date                                                                     │
 │ CHF 73,100                                                                              │
 │ Monthly | Cumulative           By account        By party           By currency         │
 │ actual line + dashed plan      label    amount   label    amount    USD      amount     │
 │ Apr       May       Jun        █████████······   ███████········    ██████···· 48.7%    │
 └─────────────────────────────────────────────────────────────────────────────────────────┘
 Departments and cost centres
 Expense records                                             [Sort by]    [Export CSV]
```

- **Filters.** Four labeled selects plus Clear filters. Use removable light-blue chips. Keep the period and basis. Show the selected CHF total prominently and the unfiltered context below it when narrowed.
- **Chart panel.** Grid `1fr 1.55fr`. Left: 160px line chart, 3px blue stroke, white-edged points and 2px dashed gray plan. Right: three equal ranked lists. Label and amount share a baseline above a 9px track. Scale account and party bars to their own maximum; currency bars represent shares of booked CHF, with original amounts shown separately.
- **Interactions.** Selecting a month, account, party or currency filters the figures, comparison and records. Select again to undo. Keep the surrounding trend visible. Monthly Cloud actuals are 21,700 / 24,400 / 27,000 versus plans 20,500 / 22,500 / 20,500. Cumulative actuals are 21,700 / 46,100 / 73,100. Selecting June on either line isolates June invoices. For unallocated slices such as a supplier or currency, omit the plan instead of fabricating it. Show **Selected CHF** and **Share of selection** in the filtered comparison.
- **Committed cost.** Title **Open at June 2026 close**, CHF 10,500. Show April, May and June snapshots of 8,950 / 11,500 / 10,500. No cumulative switch, budget line or invoices. Use **Open balances** instead of Expense records.
- **Records.** Separate white panel. Heading left, Sort by and a blue Export CSV button right. Find records, Period, Currency, Min CHF and Max CHF in one responsive row. Show matching count and CHF total. Use sortable sticky headings, a sticky total and a scroll region up to 37rem tall. Columns: General ledger, Transaction, Period, Party name, Description, Invoice, Original amount, Total amount (CHF). Default latest first, 12 per page; export all matches in the chosen order, not only this page.
- **Invoice.** Expand in place below the selected row, tinted pale blue. Group content into References, Allocation and Amounts. Make references selectable with Copy controls. Use a clearly labeled demo document link to a blank tab, never an external URL. An example June Nimbus Works line: USD 14,875.00 × 0.88 = CHF 13,090. No invoices for commitments.

## 4. Use this synthetic fixture when no sample is provided

All amounts below are CHF. Each line represents one account in one centre. Triples are **April / May / June 2026**, fiscal year 2026/27. The monthly base repeats each month; the transfer applies in May only. Annual base is a separate allocation, not the sum of the visible monthly budgets.

```text
Account                 | Category              | Department         | Centre       | Annual base | Monthly base | May transfer | Actual            | Open
62010 Cloud hosting     | Cloud services        | Technology         | Platforms    | 68000       | 18000        |  2000        | 19300/21600/23800 | 8100/10500/9300
62011 Cloud storage     | Cloud services        | Operations         | Workplace    | 5800        | 1500         |     0        | 1500/1800/2100    | 500/600/750
62012 Managed hosting   | Cloud services        | Operations         | Procurement  | 3500        | 1000         |     0        | 900/1000/1100     | 350/400/450
62020 Software licences | Software              | Technology         | Applications | 86000       | 14000        |  2000        | 15200/15800/17400 | 5200/6400/4200
62025 Monitoring tools  | Software              | Technology         | Platforms    | 35000       | 5500         |     0        | 5200/5600/6300    | 1200/1900/1000
63100 Building services | Premises              | Operations         | Workplace    | 304200      | 23500        |     0        | 21000/21400/20800 | 4700/3100/2450
65400 Advisory services | Professional services | Operations         | Procurement  | 146500      | 11000        |  1000        | 7700/9000/11100   | 5450/7100/6150
66200 Learning          | Staff development     | Corporate services | People       | 72000       | 6000         | -1000        | 3600/4700/5200    | 800/450/0
```

- Add a previous close, March 2026 (2025/26), for 62010 only: annual 18,000, monthly 17,000, actual 16,800, open 1,500. Exclude it from April onward. July is not closed.
- **Original + transfers** adds transfers through the close to the annual base and the corresponding monthly transfers to YTD budget. **Original** excludes transfers. Count each annual allocation once per fiscal year, account and centre. Variance = actual YTD minus budget YTD. Available = annual plan minus actual YTD minus the selected close's open balance. Missing plan or snapshot means **—**, not zero. Never sum open balances across months.

**Make the invoices match the charts.** Split every account-month actual into three bookings. Keep the first two in whole CHF, rounded down; the third absorbs the remainder.

| Booking | Party and original currency |
| --- | --- |
| 55% | By account: 62010 Nimbus Works/USD, 62011 Signal Grove/EUR, 62012 Nimbus Works/GBP, 62020 Orchid Labs/EUR, 62025 Signal Grove/CHF, 63100 Elm Works/CHF, 65400 Cobalt Studio/GBP, 66200 Linden Academy/EUR. |
| 30% | Meridian Partners, EUR unless the first booking is EUR, then GBP. |
| Remainder | Alpine Supply, CHF unless the first booking is CHF, then USD. |

Use references like `GL-202606-62010`, `TX-202606-62010-1-Platforms` and `INV-202606-62010-1-Platforms`. Vary period, account, sequence and centre. Divide booked CHF by the illustrative CHF-per-unit rate (USD 0.88, EUR 0.95, GBP 1.12, CHF 1.00), rounding originals to cents. Always aggregate booked CHF, never mixed originals. The Cloud services currency bars should read **USD 48.7%, EUR 31.8%, CHF 15.0%, GBP 4.5%**. For commitments use a single balance per account and close with the first party; do not split it.

## 5. Reflow, motion and acceptance

| Width | Required change |
| --- | --- |
| ≤1152px | Reduce visible record columns. Keep all hidden fields in expanded details. |
| ≤992px | Totals become a 2×2 grid in the same white strip. Stack trend above rankings. Use two columns for detail filters. |
| ≤880px | Record rows show party and period together, invoice and CHF total. Keep the expand control visible. |
| ≤752px | Stack reconciliation and ranked lists. In each availability row put the label and signed available amount above the full-width bar. Hide only the balance mini-bar. Make the chart switch full width and wrap the single new-tab note below it. |
| ≤720px | Stack trajectory above its summary; reduce vertical bars to 112px. Wrap the header, keep navigation reachable, put period below the title, and place the filter summary beneath the pill. |
| ≤640px | Keep the first breakdown column visible during horizontal table scrolling. Use 44px touch controls. Never scroll the whole page sideways. |

At **390 × 844**, use 16px side gutters. The header wraps, then title, fiscal scope, period, filters, the two-by-two totals, full-width switch, one explanatory note and the top of the budget board. Preserve exact amounts; let captions wrap. On the detail page, keep the three section links in a dedicated sticky row.

Use `cubic-bezier(.2,.8,.2,1)` for interruptible changes: bars 240ms, rankings 230ms, navigation and chevrons 160ms, disclosures 180ms, inspector about 100ms. No counting through fictitious values. Keyboard and reduced-motion paths are immediate. Distinguish hover, keyboard focus and persistent selection. Escape closes the current disclosure and returns focus to its trigger. Announce changed totals, provide text alternatives for chart marks and a clear way to reset empty results.

**Verify before reporting.** Use available local checks only. Do not claim a browser or device test you did not run.

1. At 1440, 1024, 768, 390 and 320px, compare the hierarchy to the sketches. Check clipping, focus visibility, the single new-tab notice and the absence of repeated diagonal arrows on both overview modes.
2. Confirm `725,000 − 243,100 − 24,300 = 457,600`. For Cloud services, the annual shortfall is **4,300** while the YTD overspend is **9,600**. Verify both lead to the correct explanation.
3. Open Cloud services, expand Operations, open Workplace commitments: June **750**, May **600**. Return to actuals. Confirm the unfiltered Cloud scope has **27 invoices · CHF 73,100**. Verify search, sorting, pagination, all-matches export and empty results against the same selection.
4. Keep shareable local URLs for scope, metric, query, sort, page and expanded record. Back and Forward must restore the displayed numbers, not only the address. Reopen a shared invoice with its row visible below the sticky header. Test keyboard, touch and reduced motion where available.

Report the local entry point, changed files with `path:line` evidence, observed results, visual deviations and any checks that could not run. Name one concrete decision or check per skill actually used, distinguishing missing skills from applied ones. Do not attach private data or send anything off the device.
