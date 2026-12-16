"""Synthetic annual plans and expense projections. No transaction feed or live FX."""

from collections import defaultdict
from dataclasses import asdict, dataclass, replace
from urllib.parse import quote, urlencode

from .report import GROUPS, Filters, figures, monthly_figures, scoped_rows, split


# An account's plan belongs to a specific centre, not every centre booking to it.
PLANS = {
    "2025/26": {"62010": {"Platforms": 18000}},
    "2026/27": {
        "62010": {"Platforms": 68000}, "62011": {"Workplace": 5800},
        "62012": {"Procurement": 3500}, "62020": {"Applications": 86000},
        "62025": {"Platforms": 35000}, "63100": {"Workplace": 304200},
        "65400": {"Procurement": 146500}, "66200": {"People": 72000},
    },
}
PARTIES = {
    "62010": ("Nimbus Works", "USD"), "62020": ("Orchid Labs", "EUR"),
    "62011": ("Signal Grove", "EUR"), "62012": ("Nimbus Works", "GBP"),
    "62025": ("Signal Grove", "CHF"), "63100": ("Elm Works", "CHF"),
    "65400": ("Cobalt Studio", "GBP"), "66200": ("Linden Academy", "EUR"),
}
# Illustrative centimes of CHF per original currency unit. Never used for reporting totals.
FX = {"CHF": 100, "USD": 88, "EUR": 95, "GBP": 112}
INVOICE_ITEMS = {
    "62010": ("Compute capacity", "Data transfer", "Backup storage"),
    "62011": ("Archive storage", "Storage requests", "Data retrieval"),
    "62012": ("Managed hosting", "Network access", "Backup coverage"),
    "62020": ("User licences", "Module subscriptions", "Support renewal"),
    "62025": ("Monitoring seats", "Log ingestion", "Alert delivery"),
    "63100": ("Office rent", "Building maintenance", "Cleaning services"),
    "65400": ("Advisory retainer", "Process review", "Research services"),
    "66200": ("Course fees", "Workshop facilitation", "Learning materials"),
}


def amount(value):
    return "—" if value is None else f"{value:,}".replace("-", "−")


METRICS = {"budget": "Annual budget", "actual": "Actual cost",
           "committed": "Committed cost", "available": "Available budget"}
MEASURES = {**METRICS, "ytd": "Budget YTD", "variance": "Variance YTD",
            "remaining": "Before commitments"}


def destination(filters, label="", metric="actual"):
    return "/expense?" + urlencode({**asdict(filters), "item": label, "metric": metric})


def share(value, scale):
    return f"{100 * value / scale:.3f}%" if value is not None and scale else "0%"


@dataclass
class Allocation:
    label: str
    links: dict[str, str]
    budget: str
    actual: str
    committed: str
    available: str
    shortfall: bool
    actual_width: str
    used_width: str
    budget_mark: str
    balance_width: str
    remaining: str
    ytd: str
    variance: str
    variance_note: str
    over: bool


@dataclass
class Board:
    total: Allocation
    rows: list[Allocation]
    links: dict[str, str]


@dataclass
class Division:
    total: Allocation
    centres: list[Allocation]


def annual_plan(rows, basis):
    if not rows:
        return None
    plans = PLANS.get(rows[0].fiscal_year, {})
    keys = {(r.account.split()[0], r.centre) for r in rows}
    if any(code not in plans for code, _ in keys):
        return None
    base = sum(plans[code].get(centre, 0) for code, centre in keys)
    return base if basis == "Original" else base + sum(r.transfers for r in rows)


def variance_note(row):
    if not row.variance:
        return "On budget"
    direction = "over budget" if row.variance > 0 else "under budget"
    if not row.budget:
        return "Unbudgeted" if row.actual > 0 else "Credit"
    return f"{abs(row.variance / row.budget):.1%} {direction}"


def allocation(row, plan, filters, item, scale=None, limit=0):
    before = None if plan is None else plan - row.actual
    free = None if before is None or row.committed is None else before - row.committed
    used = row.actual + (row.committed or 0)
    span = max(plan or 0, used) if scale is None else scale
    links = {k: destination(filters, item, k) for k in MEASURES}
    return Allocation(row.label, links, amount(plan), amount(row.actual), amount(row.committed), amount(free),
                      free is not None and free < 0, share(row.actual, span), share(used, span),
                      share(plan, span), share(abs(free or 0), limit), amount(before), amount(row.budget),
                      ("+" if row.variance > 0 else "") + amount(row.variance), variance_note(row), row.variance > 0)


def budget_board(lines, filters: Filters, item=""):
    """Group once; don't rebuild the entire report for every displayed row."""
    _, rows = scoped_rows(lines, filters, item)
    total = allocation(figures("Total", rows, filters.period, filters.basis),
                       annual_plan(rows, filters.basis), filters, item)
    groups = replace(filters, group="Account") if item else filters
    values = []
    scale = limit = 0
    for label, part in split(rows, GROUPS[groups.group]).items():
        result = figures(label, part, filters.period, filters.basis)
        plan = annual_plan(part, filters.basis)
        used = result.actual + (result.committed or 0)
        scale = max(scale, used, plan or 0)
        if plan is not None and result.committed is not None:
            limit = max(limit, abs(plan - used))
        values.append((result, plan, used))
    values.sort(key=lambda r: -r[2])
    return Board(total, [allocation(r, plan, groups, r.label, scale, limit) for r, plan, _ in values],
                 {k: total.links[k] for k in METRICS})


def compare_units(rows, filters, item):
    divisions = []
    scale = sum(r.actual for r in rows)

    def unit(label, part, scope):
        return allocation(figures(label, part, scope.period, scope.basis),
                          annual_plan(part, scope.basis), scope, item, scale)

    for department, group in sorted(split(rows, "department").items()):
        scope = replace(filters, department=department)
        centres = [unit(name, part, replace(scope, centre=name))
                   for name, part in sorted(split(group, "centre").items())]
        divisions.append(Division(unit(department, group, scope), centres))
    return divisions


@dataclass
class Mark:
    label: str
    value: str
    size: str


@dataclass
class CurrencyMark(Mark):
    original: str
    percentage: str


@dataclass
class Entry:
    period: str
    account: str
    party: str
    currency: str
    value: str
    ledger: str
    transaction: str
    description: str
    original: str
    rate: str
    department: str
    centre: str
    invoice: str


def money(cents):
    if cents is None:
        return "—"
    whole, fraction = divmod(abs(cents), 100)
    return ("−" if cents < 0 else "") + f"{whole:,}.{fraction:02d}"


def sample_records(row, committed):
    """Split only synthetic actuals. Allocate the rounding remainder to the last invoice."""
    code = row.account.split()[0]
    party, currency = PARTIES.get(code, ("Unassigned", "CHF"))
    descriptions = INVOICE_ITEMS.get(code, ("Services", "Materials", "Support"))
    if committed:
        parts = [(party, currency, row.committed, "Open commitment")]
    else:
        first, second = row.actual * 55 // 100, row.actual * 30 // 100
        parts = [
            (party, currency, first, descriptions[0]),
            ("Meridian Partners", "EUR" if currency != "EUR" else "GBP", second, descriptions[1]),
            ("Alpine Supply", "CHF" if currency != "CHF" else "USD", row.actual - first - second, descriptions[2]),
        ]
    period = row.period.replace("-", "")
    ledger = f"GL-{period}-{code}"
    for index, (vendor, unit, value, description) in enumerate(parts, 1):
        reference = f"{period}-{code}-{index}-{quote(row.centre, safe='')}"
        rate = FX[unit]
        cents = None if value is None else (value * 10000 + rate // 2) // rate
        yield value, cents, Entry(
            row.period, row.account, vendor, unit, amount(value), ledger,
            ("PO-" if committed else "TX-") + reference, description, money(cents),
            money(rate), row.department, row.centre, "" if committed else "INV-" + reference,
        )


@dataclass
class Exploration:
    label: str
    scope: str
    total: str
    accounts: list[Mark]
    parties: list[Mark]
    currencies: list[CurrencyMark]
    months: list[Mark]
    path: str
    records: list[Entry]
    plan: Board | None
    divisions: list[Division]


def explore(lines, filters, item, metric="actual", largest_first=False):
    if metric not in MEASURES:
        return None
    _, relevant = scoped_rows(lines, filters, item)
    if not relevant:
        return None
    scope = " · ".join(filter(None, (filters.department, filters.centre, filters.period, filters.basis)))
    divisions = compare_units(relevant, filters, item)
    if metric not in ("actual", "committed"):
        board = budget_board(lines, filters, item)
        return Exploration(item or MEASURES[metric], scope, getattr(board.total, metric),
                           [], [], [], [], "", [], board, divisions)

    committed = metric == "committed"

    focus = figures(item, relevant, filters.period, filters.basis)
    series = [(m.label, getattr(m, metric)) for m in monthly_figures(lines, relevant, filters)]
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

    accounts, parties, currencies, originals = (defaultdict(int) for _ in range(4))
    entries = []
    for r in relevant:
        if committed and r.period != filters.period:
            continue
        for value, cents, record in sample_records(r, committed):
            if value is not None:
                accounts[r.account] += value
                parties[record.party] += value
                currencies[record.currency] += value
                originals[record.currency] += cents
            entries.append((r.period, value, record))
    entries.sort(key=lambda e: ((e[1] or 0), e[0]) if largest_first else (e[0], e[1] or 0), reverse=True)
    total = getattr(focus, metric)

    def ranks(group):
        if total is None:
            return []
        largest = max(group.values(), default=0)
        return [Mark(k, amount(v), share(v, largest)) for k, v in sorted(group.items(), key=lambda x: -x[1])]

    split = [CurrencyMark(mark.label, mark.value, share(currencies[mark.label], total), money(originals[mark.label]),
                          f"{currencies[mark.label] / total:.1%}" if total else "—")
             for mark in ranks(currencies)]
    return Exploration(item or METRICS[metric], scope, amount(total), ranks(accounts), ranks(parties), split,
                       months, " ".join(path), [e[2] for e in entries], None, divisions)
