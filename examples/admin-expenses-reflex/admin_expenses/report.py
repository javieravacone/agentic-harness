"""Reporting contract: monthly flows and a separate month-end commitment snapshot."""

from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass


GROUPS = {"Category": "category", "Cost centre": "centre", "Account": "account"}
BUDGETS = ("Original + transfers", "Original")


@dataclass(frozen=True)
class Expense:
    period: str  # YYYY-MM
    fiscal_year: str
    closed: bool
    department: str
    centre: str
    category: str
    account: str
    original: int
    transfers: int
    actual: int
    committed: int | None


@dataclass(frozen=True)
class Filters:
    period: str
    department: str = ""
    centre: str = ""
    basis: str = BUDGETS[0]
    group: str = "Category"


@dataclass(frozen=True)
class Figures:
    label: str
    budget: int
    actual: int
    committed: int | None

    @property
    def variance(self) -> int:
        return self.actual - self.budget


@dataclass
class Report:
    fiscal_year: str
    total: Figures | None
    rows: list[Figures]
    months: list[Figures]
    accounts: list[Figures]


def closed_periods(lines: Sequence[Expense]) -> list[str]:
    return sorted({r.period for r in lines if r.closed})


def _figures(label: str, lines: list[Expense], cutoff: str, basis: str,
             expected: set[tuple[str, str]] | None = None) -> Figures:
    # A missing month-end snapshot must not silently become zero or a partial sum.
    keys = expected if expected is not None else {(r.centre, r.account) for r in lines}
    snapshots = {(r.centre, r.account): r.committed for r in lines if r.period == cutoff}
    known = snapshots.keys() == keys and None not in snapshots.values()
    budget = sum(r.original for r in lines)
    if basis == "Original + transfers":
        budget += sum(r.transfers for r in lines)
    return Figures(label, budget, sum(r.actual for r in lines),
                   sum(v for v in snapshots.values() if v is not None) if known else None)


def _split(lines: list[Expense], field: str) -> dict[str, list[Expense]]:
    groups = defaultdict(list)
    for row in lines:
        groups[getattr(row, field)].append(row)
    return groups


def build_report(lines: Sequence[Expense], filters: Filters, selected: str = "") -> Report:
    """Apply scope once so the headline, breakdown and detail can be reconciled."""
    year = next((r.fiscal_year for r in lines if r.closed and r.period == filters.period), "")
    scope = [r for r in lines if r.closed and r.fiscal_year == year and r.period <= filters.period
             and (not filters.department or filters.department == r.department)
             and (not filters.centre or filters.centre == r.centre)]
    if not scope:
        return Report(year, None, [], [], [])
    groups = _split(scope, GROUPS[filters.group])

    def ranked(parts: dict[str, list[Expense]]) -> list[Figures]:
        figures = [_figures(k, v, filters.period, filters.basis) for k, v in parts.items()]
        return sorted(figures, key=lambda r: (-r.variance, r.label))

    detail = groups.get(selected, [])
    months = []
    seen = set()
    for period, entries in sorted(_split(detail, "period").items()):
        seen.update((r.centre, r.account) for r in entries)
        months.append(_figures(period, entries, period, filters.basis, expected=seen))
    return Report(year, _figures("Total", scope, filters.period, filters.basis), ranked(groups),
                  months, ranked(_split(detail, "account")))
