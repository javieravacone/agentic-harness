"""Monthly spending, fiscal-to-date history and comparisons of two closed months."""

from dataclasses import dataclass, replace
from datetime import date

from .analysis import amount, destination, share
from .report import Figures, Filters, build_report, closed_periods, split


@dataclass
class TrendCell:
    actual: str
    budget: str
    description: str
    href: str
    tint: str = ""
    height: str = ""
    bottom: str = ""


@dataclass
class TrendRow:
    label: str
    cells: list[TrendCell]
    change: str = ""


@dataclass
class Trend:
    months: list[str]
    rows: list[TrendRow]
    total: TrendRow
    summary: str = ""
    zero: str = "0%"


@dataclass
class _Column:
    filters: Filters
    label: str
    period_name: str
    rows: dict[str, Figures]
    total: Figures | None


def thousands(value: int) -> str:
    """Keep at least one decimal and never round a small expense down to zero."""
    text = f"{value / 1000:,.3f}".rstrip("0").replace("-", "−")
    return text + "0" if text.endswith(".") else text


def _change(before: Figures | None, after: Figures | None) -> int | None:
    return None if before is None or after is None else after.actual - before.actual


def _signed(value: int | None) -> str:
    if value is None:
        return "—"
    return ("+" if value > 0 else "") + thousands(value) + "k CHF"


def _summary(before, after, changes, ranked):
    delta = _change(before, after)
    if delta is None:
        return "One month is missing spending data for these filters. Choose another pair."
    if delta:
        verb = "rose" if delta > 0 else "fell"
        percent = f" ({abs(delta) / before.actual:.1%})" if before.actual > 0 else ""
        text = f"Spending {verb} by {thousands(abs(delta))}k CHF{percent}."
    else:
        text = "Total spending was unchanged."
    if None in changes.values():
        return text + " Totals include all reported costs. A missing month prevents a category comparison."
    if ranked and changes[ranked[0]]:
        top = ranked[0]
        return text + f" Largest change: {top} ({_signed(changes[top])})."
    return text


def build_trend(lines, scope: Filters, cumulative: bool, compare_from: str = "") -> Trend:
    periods = [p for p in closed_periods(lines) if p <= scope.period]
    comparing = compare_from in periods[:-1]
    if comparing:
        periods = [compare_from, periods[-1]]
        cumulative = False

    by_period = split(lines, "period")
    columns = []
    labels = set()
    starts = {}
    for period in periods:
        filters = replace(scope, period=period, group="Category")
        # A single close gives monthly flows. The full input lets build_report
        # apply the fiscal-year boundary exactly as the spending chart does.
        report = build_report(lines if cumulative else by_period[period], filters)
        rows = {r.label: r for r in report.rows}
        labels.update(rows)
        month = date.fromisoformat(period + "-01")
        start = starts.setdefault(report.fiscal_year, month)
        label, name = f"{month:%b %Y}", f"{month:%B %Y}"
        if cumulative and start != month:
            first = start.strftime("%b" if start.year == month.year else "%b %Y")
            label, name = f"{first}–{label}", f"{start:%B %Y} to {name}"
        columns.append(_Column(filters, label, name, rows, report.total))

    # Only the column totals set the shared bar scale. Credits extend below zero.
    totals = [0] + [col.total.actual for col in columns if col.total is not None]
    low = min(totals)
    span = max(totals) - low
    peak = max((row.actual for col in columns for row in col.rows.values()), default=0)

    def cell(column: _Column, label: str = "") -> TrendCell:
        row = column.rows.get(label) if label else column.total
        if row is None:
            return TrendCell("—", "—", "No data", "")
        href = destination(column.filters, label)
        if not cumulative:
            href += "&month=" + column.filters.period
        description = (f"{label or 'Total'} · {column.period_name} · Actual CHF {amount(row.actual)} · "
                       f"Budget CHF {amount(row.budget)} · Variance CHF {amount(row.variance)}")
        result = TrendCell(thousands(row.actual), thousands(row.budget), description, href)
        if label:
            intensity = max(0, row.actual) / peak if peak > 0 else 0
            result.tint = f"rgba(25, 78, 232, {0.025 + 0.16 * intensity:.3f})"
        else:
            result.height = share(abs(row.actual), span)
            result.bottom = share(min(0, row.actual) - low, span)
        return result

    total = TrendRow("Total spent", [cell(col) for col in columns])
    ranked = sorted(labels)
    changes = {}
    summary = ""
    if comparing:
        before, after = columns
        changes = {k: _change(before.rows.get(k), after.rows.get(k)) for k in labels}
        ranked.sort(key=lambda k: (changes[k] is None, -abs(changes[k] or 0)))
        total.change = _signed(_change(before.total, after.total))
        summary = _summary(before.total, after.total, changes, ranked)
    rows = [TrendRow(k, [cell(col, k) for col in columns], _signed(changes[k]) if comparing else "")
            for k in ranked]
    return Trend([col.label for col in columns], rows, total, summary, share(-low, span))
