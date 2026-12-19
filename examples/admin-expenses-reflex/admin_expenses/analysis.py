"""Synthetic annual plans and expense projections. No transaction feed or live FX."""

from collections import defaultdict
from dataclasses import asdict, dataclass, replace
from datetime import date
from urllib.parse import quote, urlencode

from .report import GROUPS, Filters, figures, monthly_figures, scoped_rows, split
from .records import PAGE_SIZE, RecordQuery, records_csv, select_records, sort_records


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
    explanation: str = ""
    selected: str = ""
    portion: str = ""
    selection_link: str = ""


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
    # All measures share one encoded scope. Only their fixed metric names differ.
    prefix = destination(filters, item, "")
    links = {k: prefix + k for k in MEASURES}
    if free is None:
        explanation = "The annual plan or closing balance is incomplete."
    elif before < 0:
        explanation = f"Actual spending alone exceeds the annual plan by CHF {amount(-before)}."
    elif free < 0:
        explanation = f"Open commitments exceed the remaining CHF {amount(before)} by CHF {amount(-free)}."
    else:
        explanation = "Annual plan less actual spending and outstanding commitments."
    return Allocation(row.label, links, amount(plan), amount(row.actual), amount(row.committed), amount(free),
                      free is not None and free < 0, share(row.actual, span), share(used, span),
                      share(plan, span), share(abs(free or 0), limit), amount(before), amount(row.budget),
                      ("+" if row.variance > 0 else "") + amount(row.variance), variance_note(row), row.variance > 0,
                      explanation)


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


def selected_units(divisions, entries, metric, query, total):
    """A currency, party or invoice selection has no annual allocation of its own."""
    amounts = defaultdict(int)
    for value, _, record in entries:
        amounts[record.department, ""] += value or 0
        amounts[record.department, record.centre] += value or 0
    options = {k: v for k, v in asdict(query).items() if v and k != "page"}

    def selected(row, key):
        value = amounts[key]
        return replace(row, selected=amount(value), actual_width=share(value, total),
                       portion=f"{value / total:.1%}" if total else "—",
                       selection_link=row.links[metric] + "&" + urlencode(options))

    result = []
    for division in divisions:
        name = division.total.label
        if (name, "") in amounts:
            result.append(Division(selected(division.total, (name, "")),
                                   [selected(c, (name, c.label)) for c in division.centres
                                    if (name, c.label) in amounts]))
    return result


@dataclass
class Mark:
    label: str
    value: str
    size: str


@dataclass
class MonthMark(Mark):
    budget: str
    note: str


@dataclass
class RankMark(Mark):
    percentage: str


@dataclass
class CurrencyMark(RankMark):
    original: str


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
    accounts: list[RankMark]
    parties: list[RankMark]
    currencies: list[CurrencyMark]
    months: list[MonthMark]
    path: str
    records: list[Entry]
    plan: Board | None
    divisions: list[Division]
    context_total: str = ""
    count: int = 0
    page: int = 1
    pages: int = 1
    error: str = ""
    budget_path: str = ""
    filtered: bool = False


def trend_points(months, matching, committed, query):
    """Keep the series in context when a single month is selected."""
    series = []
    actual = budget = 0
    for m in months:
        if committed:
            value = None if m.committed is None else matching[m.label]
            series.append((m.label, value, None))
            continue
        if query.trend == "monthly":
            actual = budget = 0
        actual += matching[m.label]
        budget += m.budget
        # An invoice search or a currency slice has no assigned budget.
        series.append((m.label, actual, None if query.filtered else budget))

    peak = max((max(v or 0, b or 0) for _, v, b in series), default=0)
    paths = [[], []]
    points = []
    for index, (label, value, plan) in enumerate(series):
        note = f"{value / plan:.1%} of plan" if plan and value is not None else ""
        points.append(MonthMark(label, amount(value), share(value, peak), amount(plan), note))
        for axis, number in enumerate((value, plan)):
            if number is not None:
                x = (index + .5) * 300 / len(series)
                y = 96 - 90 * number / (peak or 1)
                connected = index and series[index - 1][axis + 1] is not None
                paths[axis].append(f"{'L' if connected else 'M'}{x:.2f} {y:.2f}")
    return points, " ".join(paths[0]), " ".join(paths[1])


def matching_records(relevant, filters, committed, query):
    selected = query.month or (filters.period if committed else "")
    matching = defaultdict(int)
    entries = []
    for value, cents, record in select_records(relevant, committed, query, sample_records):
        matching[record.period] += value or 0
        if not selected or record.period == selected:
            entries.append((value, cents, record))
    sort_records(entries, query.order)
    return matching, entries


def export_records(lines, filters, item, metric, query):
    _, rows = scoped_rows(lines, filters, item)
    if metric == "committed":
        period = query.month or filters.period
        snapshot = figures(item, [r for r in rows if r.period <= period], period, filters.basis)
        if snapshot.committed is None:
            return ""
    _, entries = matching_records(rows, filters, metric == "committed", query)
    return records_csv(entries)


def explore(lines, filters, item, metric="actual", largest_first=False, *, query=None):
    if metric not in MEASURES:
        return None
    _, relevant = scoped_rows(lines, filters, item)
    if not relevant:
        return None
    close = date.fromisoformat(filters.period + "-01").strftime("%B %Y")
    scope = " · ".join(filter(None, (filters.department, filters.centre, close, filters.basis)))
    divisions = compare_units(relevant, filters, item)
    if metric not in ("actual", "committed"):
        board = budget_board(lines, filters, item)
        return Exploration(item or MEASURES[metric], scope, getattr(board.total, metric),
                           [], [], [], [], "", [], board, divisions)

    committed = metric == "committed"
    paginated = query is not None
    query = query or RecordQuery(order="-value" if largest_first else "-period")
    focus = figures(item, relevant, filters.period, filters.basis)
    series = monthly_figures(lines, relevant, filters)
    matching, entries = matching_records(relevant, filters, committed, query)
    months, path, budget_path = trend_points(series, matching, committed, query)
    selected = next((m for m in series if m.label == (query.month or filters.period)), None)
    unknown = committed and (selected is None or selected.committed is None)
    error = query.bounds()[2]
    if query.month and selected is None:
        error = "No data for this period."
    total = None if unknown or error else sum(value for value, _, _ in entries)
    filtered = bool(query.month or query.filtered)
    if filtered:
        divisions = selected_units(divisions, entries, metric, query, total) if total is not None else []

    accounts, parties, currencies, originals = (defaultdict(int) for _ in range(4))
    for value, cents, record in entries:
        if value is not None:
            accounts[record.account] += value
            parties[record.party] += value
            currencies[record.currency] += value
            originals[record.currency] += cents

    def ranks(group):
        if total is None:
            return []
        largest = max(group.values(), default=0)
        return [RankMark(k, amount(v), share(v, largest), f"{v / total:.1%}" if total else "—")
                for k, v in sorted(group.items(), key=lambda x: -x[1])]

    split = [CurrencyMark(mark.label, mark.value, share(currencies[mark.label], total), mark.percentage,
                          money(originals[mark.label]))
             for mark in ranks(currencies)]
    count = len(entries)
    pages = max(1, (count + PAGE_SIZE - 1) // PAGE_SIZE) if paginated else 1
    page = min(pages, max(query.page, 1))
    if paginated:
        entries = entries[(page - 1) * PAGE_SIZE:page * PAGE_SIZE]
    return Exploration(item or METRICS[metric], scope, amount(total), ranks(accounts), ranks(parties), split,
                       months, path, [e[2] for e in entries], None, divisions, amount(getattr(focus, metric)),
                       count, page, pages, error, budget_path, filtered)
