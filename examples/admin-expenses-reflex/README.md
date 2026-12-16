# Administrative expenses

A local Reflex dashboard for comparing fiscal year-to-date spending with budget. It opens on the latest closed sample period. Choose a category, cost centre or account to see the monthly figures behind it. All data is synthetic; there is no database connection.

## Run it

From this directory, with Python 3.12:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m reflex run
```

Open <http://localhost:3000>. On Linux, make sure `unzip` is available. The first build may download Bun from GitHub as well as frontend packages from the registry. In a restricted environment, use an approved preconfigured toolchain and dependency cache.

![Synthetic expense report with a monthly comparison, period summary and interactive expense table](docs/previews/desktop.png)

[Mobile preview](docs/previews/mobile.png) · [Navigation and input handling](assets/report-nav.js) · [Layout and motion](assets/ledger.css)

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
```

The overview uses the [Zentra dashboard](https://dribbble.com/shots/26446179-Dashboard-for-payment-and-business-analytics) as a visual reference. Each blue bar is cumulative actual spending, and its horizontal marker is the budget for the same close. Focus or hover a month for exact figures. Use **View detail** beside the largest overspend to open the corresponding group with the current filters intact.

Bars rise on entry and resize when the reporting scope changes. The month inspector, filters and expanded rows use short transitions. With reduced motion enabled, every value and interaction remains available without animation. Amounts never count up.
