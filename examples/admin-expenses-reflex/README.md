# Administrative expenses

A local Reflex dashboard for comparing fiscal year-to-date spending with budget. It opens on the latest closed sample period. Choose a category, cost centre or account to see the monthly figures behind it. All data is synthetic; there is no database connection.

[Development token usage and estimated API cost](docs/token-usage.md) covers the work to build this example, not the expenses it displays.

## Run it

From this directory, with Python 3.12:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m reflex run
```

Open <http://localhost:3000>. On Linux, make sure `unzip` is available. The first build may download Bun from GitHub as well as frontend packages from the registry. In a restricted environment, use an approved preconfigured toolchain and dependency cache.

![Synthetic expense report with a monthly comparison, period summary and interactive expense table](docs/previews/desktop.png)

[Mobile preview](docs/previews/mobile.png) · [Budget reconciliation](docs/previews/reconciliation.png) · [Actual cost explorer](docs/previews/detail.png) · [Navigation and input handling](assets/report-nav.js) · [Layout and motion](assets/explorer.css)

Select **Annual budget**, **Actual cost**, **Committed cost**, **Available budget** or a group to open its details in a new tab with the same report filters. A single note beside the chart switch explains this behavior. Hover or focus a label to see its underline. The chevron in the breakdown expands monthly detail in place.

Blue shows actual costs; amber stripes mark open commitments. The black marker is the full-year plan.

Annual allocations and illustrative invoice data live in [analysis.py](admin_expenses/analysis.py). The revised annual plan includes transfers through the selected close. Available budget subtracts actual spending to date and the current commitment snapshot. Missing balances remain unknown.

Select the **−4,300** available for **Cloud services** in June 2026. The full-year plan of CHF 79,300 less CHF 73,100 of actual costs leaves CHF 6,200 before CHF 10,500 of commitments. Expand **Operations** to see the Workplace shortfall of CHF 350 and the CHF 50 left in Procurement. Each amount links to that measure and scope. **Variance** compares actual costs with the *year-to-date* budget of CHF 63,500, not with the annual plan.

The demo assigns each annual allocation to a fiscal year, account code and centre. A second centre using a known code does not inherit the first centre's allocation. An unknown account plan or an absent closing balance is shown as **—**, not silently added as zero.

In **Actual cost**, expand a transaction to see its [invoice details](docs/previews/invoice.png). Each synthetic account-month is split into three demo invoices (55%, 30%, remainder). Original amounts use fixed sample rates rounded to currency cents. **By currency** groups those originals separately and shows each currency's share of the booked CHF total. Invoice PDF links open a blank tab. **Committed cost** shows only the selected close's outstanding balances, not invoices.

The explorer has independent department, cost centre, category and account filters. Change the department to refresh the available centres; compatible selections stay in place. **Clear filters** keeps the selected period and budget basis. For June 2026, **Cloud services** spans Technology / Platforms (CHF 64,700) and Operations / Workplace and Procurement (CHF 5,400 and CHF 3,000). Changing the explorer does not change the overview tab.

## Compare monthly history

Open **Cost trend** in the header or visit [the history view](http://localhost:3000/history/). The new tab inherits the overview's period, department, centre and budget basis. Changing them here does not change the overview.

The [monthly history](docs/previews/history.png) opens in **Monthly**. Each blue bar shows total spending for the month directly below it, on a common scale. Read down the column for the categories. **16.8k CHF means 16,800 Swiss francs.** Darker cells indicate higher spending, not overspending. Select **Show budgets** for the planned amounts. Select a total or category amount to open its expenses in full CHF in a new tab.

Use **Compare months** to [see what changed](docs/previews/compare-months.png). Choose an earlier **From month** and a later **To month**. Rows are ordered by the size of the change, including decreases. For example, [May to June 2026](http://localhost:3000/history/?period=2026-06&mode=compare&from=2026-05) rose from 80.9k CHF to 87.8k CHF (+8.5%). Cloud services had the largest increase (+2.6k CHF). A dash means a month is missing, not zero: the report shows the available amounts without calculating a change for that category.

**Cumulative** shows spending from the first available close in each fiscal year. The April–June total of 243.1k CHF matches Spending trajectory; June alone was 87.8k CHF. Scroll horizontally for earlier months on small screens.

## Investigate a cost

1. Choose a month, account, party or currency in the charts. Select it again to undo, or remove an active filter. **Cumulative** changes the trend, not the records: selecting June still isolates June. The dashed line shows the matching budget; it disappears for slices without an allocated budget.
2. **Find records** matches invoice, transaction, ledger, party, account or description. Min/max are inclusive CHF amounts. Sort with a column heading or **Sort by**. Original amounts sort within currency. **Clear selection** removes record filters while retaining the organizational scope.
3. Expand a transaction to copy its references. **Export CSV** includes every matching row in the selected order, not just the current page of 12. Original currency and booked CHF are separate fields. Export is disabled for empty results or an incomplete snapshot.
4. Use Back/Forward or copy the URL to reopen the investigation, including the metric, filters, ordering, page and expanded record. These sample searches are visible in URLs and browser history; use synthetic data only.

Use **Charts**, **Compare** and **Records** to jump directly between sections, including on a phone. On the overview, hover, tap or focus a month in **Spending trajectory** for exact values. Escape dismisses the inspector without moving focus. In the breakdown and records tables, Enter or Space toggles a disclosure and Escape returns focus to its trigger.

## Try one comparison

Select **June 2026 → Technology → Platforms**, with **Original + transfers**. Budget is **CHF 72,500**, actual is **CHF 81,800**, and open commitments are **CHF 10,300**. Change *Group by* from *Category* to *Account*: none of those totals should move. Select *62010 Cloud hosting* to see the monthly activity.

## Where to iterate

| Change | File |
| --- | --- |
| Add or change demonstration figures | `admin_expenses/sample.csv` |
| Replace the sample provider | `admin_expenses/sample.py` |
| Change groupings, fiscal scope or calculations | `admin_expenses/report.py` |
| Change display formats or filter behaviour | `admin_expenses/state.py` |
| Change the screen layout or visual tokens | `admin_expenses/admin_expenses.py`, `assets/ledger.css` |

The sample has one row per month, cost centre and account. Amounts are whole CHF. Budget and actual are **monthly flows**; commitments are **outstanding balances at month end**, never added across months. The date selector includes closed periods only. A blank commitment is unknown, not zero. Variance is actual minus budget; a positive variance is an overspend.

This is a local example, not an authenticated finance application. Use synthetic inputs only.

## Checks

```sh
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m reflex export --frontend-only --no-zip
```

With the example running on port 3000 and Node, Playwright and its Chromium browser available:

```sh
node tests/report-nav.browser.mjs
node tests/expense-row.browser.mjs
node tests/explorer.browser.mjs
node tests/investigation.browser.mjs
node tests/accessibility.browser.mjs
node tests/history.browser.mjs
```

The overview uses the [Zentra dashboard](https://dribbble.com/shots/26446179-Dashboard-for-payment-and-business-analytics) as a visual reference. Switch to **Spending trajectory** to see cumulative actual spending against the YTD budget at each close. Focus or hover a month for exact figures. Use **View detail** beside the largest overspend to open the corresponding group with the current filters intact.

Bars rise on entry and resize when the reporting scope changes. The month inspector, filters and expanded rows use short transitions. With reduced motion enabled, every value and interaction remains available without animation. Amounts never count up.
