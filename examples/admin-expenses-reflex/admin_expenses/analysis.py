"""Synthetic annual plans and expense projections. No transaction feed or live FX."""

from collections import defaultdict
from dataclasses import asdict, dataclass, replace
from urllib.parse import urlencode

from .report import GROUPS, Filters, build_report


# Demo annual allocations are independent of the monthly YTD budget.
PLANS = {
    "2025/26": {"62010": 18000},
    "2026/27": {"62010": 68000, "62020": 86000, "62025": 35000,
                "63100": 310000, "65400": 150000, "66200": 72000},
}
PARTIES = {
    "62010": ("Nimbus Works", "USD"), "62020": ("Orchid Labs", "EUR"),
    "62025": ("Signal Grove", "CHF"), "63100": ("Elm Works", "CHF"),
    "65400": ("Cobalt Studio", "GBP"), "66200": ("Linden Academy", "EUR"),
}


def amount(value):
    return "—" if value is None else f"{value:,}".replace("-", "−")


METRICS = {"budget": "Annual budget", "actual": "Actual cost",
           "committed": "Committed cost", "available": "Available budget"}


def destination(filters, label="", metric="actual"):
    return "/expense?" + urlencode({**asdict(filters), "item": label, "metric": metric})


def share(value, scale):
    return f"{100 * value / scale:.3f}%" if value is not None and scale else "0%"


@dataclass
class Allocation:
    label: str
    href: str
    budget: str
    actual: str
    committed: str
    available: str
    shortfall: bool
    actual_width: str
    used_width: str
    budget_mark: str
    balance_width: str


@dataclass
class Board:
    total: Allocation
    rows: list[Allocation]
    links: dict[str, str]


def budget_board(lines, filters: Filters):
    report = build_report(lines, filters)
    original = build_report(lines, replace(filters, basis="Original"))
    original_budgets = {r.label: r.budget for r in original.rows}
    plans = PLANS.get(report.fiscal_year, {})
    values = []
    for row in report.rows:
        accounts = build_report(lines, filters, row.label).accounts
        allocations = [plans.get(a.label.split()[0]) for a in accounts]
        plan = None if None in allocations else sum(allocations) + row.budget - original_budgets[row.label]
        values.append((row.label, plan, row.actual, row.committed))

    def remaining(plan, actual, committed):
        return None if plan is None or committed is None else plan - actual - committed

    scale = max((max(plan or 0, actual + (committed or 0)) for _, plan, actual, committed in values), default=0)
    limit = max((abs(remaining(*row[1:]) or 0) for row in values), default=0)

    def allocation(label, plan, actual, committed):
        balance = remaining(plan, actual, committed)
        combined = actual + (committed or 0)
        span = max(plan or 0, combined) if label == "Total" else scale
        return Allocation(label, destination(filters, label), amount(plan), amount(actual), amount(committed),
                          amount(balance), balance is not None and balance < 0, share(actual, span),
                          share(combined, span), share(plan, span), share(abs(balance or 0), limit))

    total = report.total
    plan = sum(r[1] for r in values) if values and all(r[1] is not None for r in values) else None
    headline = allocation("Total", plan, total.actual if total else 0, total.committed if total else None)
    values.sort(key=lambda r: -(r[2] + (r[3] or 0)))
    return Board(headline, [allocation(*row) for row in values],
                 {key: destination(filters, metric=key) for key in METRICS})


@dataclass
class Mark:
    label: str
    value: str
    size: str


@dataclass
class Entry:
    period: str
    account: str
    party: str
    currency: str
    value: str


@dataclass
class Exploration:
    label: str
    scope: str
    total: str
    accounts: list[Mark]
    parties: list[Mark]
    currencies: list[Mark]
    months: list[Mark]
    path: str
    records: list[Entry]
    plan: Board | None


def explore(lines, filters, item, metric="actual", largest_first=False):
    if metric not in METRICS:
        return None
    report = build_report(lines, filters, item)
    focus = next((r for r in report.rows if r.label == item), None) if item else report.total
    if focus is None:
        return None
    scope = " · ".join((filters.group, filters.department or "All departments", filters.centre or "All cost centres",
                        filters.period, filters.basis))
    if metric in ("budget", "available"):
        board = budget_board(lines, filters)
        return Exploration(METRICS[metric], scope, getattr(board.total, metric), [], [], [], [], "", [], board)

    committed = metric == "committed"

    def matches(r):
        return (r.closed and r.fiscal_year == report.fiscal_year and r.period <= filters.period
                and (not filters.department or filters.department == r.department)
                and (not filters.centre or filters.centre == r.centre)
                and (not item or getattr(r, GROUPS[filters.group]) == item))

    relevant = [r for r in lines if matches(r)]
    series = []
    for period in sorted({r.period for r in relevant}):
        subset = relevant if committed else [r for r in relevant if r.period == period]
        month = build_report(subset, replace(filters, period=period)).total
        series.append((period, getattr(month, metric)))
    peak = max((v or 0 for _, v in series), default=0)
    path = []
    months = []
    connected = False
    for index, (period, value) in enumerate(series):
        months.append(Mark(period, amount(value), share(value, peak)))
        if value is not None:
            x = (index + .5) * 300 / len(series)
            y = 96 - 90 * value / (peak or 1)
            path.append(f"{'L' if connected else 'M'}{x:.2f} {y:.2f}")
        connected = value is not None

    # The sample grain is one account per centre and month, not individual invoices.
    aggregates = [defaultdict(int) for _ in range(3)]
    entries = []
    for r in relevant:
        if committed and r.period != filters.period:
            continue
        party, currency = PARTIES.get(r.account.split()[0], ("Unassigned", "—"))
        value = getattr(r, metric)
        if value is not None:
            for group, key in zip(aggregates, (r.account, party, currency)):
                group[key] += value
        entries.append((r.period, value, Entry(r.period, r.account, party, currency, amount(value))))
    entries.sort(key=lambda e: ((e[1] or 0), e[0]) if largest_first else (e[0], e[1] or 0), reverse=True)
    total = getattr(focus, metric)

    def ranks(group):
        if total is None:
            return []
        largest = max(group.values(), default=0)
        return [Mark(k, amount(v), share(v, largest)) for k, v in sorted(group.items(), key=lambda x: -x[1])]

    return Exploration(item or METRICS[metric], scope, amount(total), *(ranks(g) for g in aggregates),
                       months, " ".join(path), [e[2] for e in entries], None)
