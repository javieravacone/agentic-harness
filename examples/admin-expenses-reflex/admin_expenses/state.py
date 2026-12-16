"""Translate the report into display values. Components never add financial amounts."""

from dataclasses import dataclass
from datetime import date

import reflex as rx

from .analysis import MEASURES, Board, Exploration, budget_board, destination, explore, variance_note
from .report import BUDGETS, GROUPS, Figures, Filters, build_report, closed_periods
from .sample import load_sample


SAMPLE = load_sample()
PERIODS = closed_periods(SAMPLE)
LATEST = PERIODS[-1] if PERIODS else ""
DEPARTMENTS = sorted({r.department for r in SAMPLE if r.closed})


def month_name(period: str) -> str:
    return date.fromisoformat(period + "-01").strftime("%B %Y")


def number(value: int | None) -> str:
    return "—" if value is None else f"{value:,}".replace("-", "−")


@dataclass
class DisplayRow:
    label: str
    budget: str
    actual: str
    committed: str
    variance: str
    over: bool
    show_plot: bool
    actual_width: str
    budget_mark: str
    note: str = ""


def display(row: Figures, scale: int = 0, monthly: bool = False) -> DisplayRow:
    def percent(value: int) -> str:
        return f"{100 * value / scale:.2f}%" if scale else "0%"

    return DisplayRow(
        month_name(row.label) if monthly else row.label,
        number(row.budget), number(row.actual), number(row.committed),
        ("+" if row.variance > 0 else "") + number(row.variance), row.variance > 0,
        bool(scale) and min(row.actual, row.budget) >= 0, percent(row.actual), percent(row.budget), variance_note(row),
    )


@dataclass
class DashboardView:
    fiscal_year: str
    period_label: str
    has_data: bool
    position_amount: str
    position_label: str
    total: DisplayRow
    rows: list[DisplayRow]
    months: list[DisplayRow]
    accounts: list[DisplayRow]


class DashboardState(rx.State):
    period: str = LATEST
    department: str = ""
    centre: str = ""
    basis: str = BUDGETS[0]
    group: str = "Category"
    selected: str = ""
    show_budget: bool = True

    @rx.event
    def select_budget(self, enabled: bool):
        self.show_budget = enabled

    @rx.var
    def expense_links(self) -> dict[str, dict[str, str]]:
        filters = Filters(self.period, self.department, self.centre, self.basis, self.group)
        return {row.label: {metric: destination(filters, row.label, metric) for metric in MEASURES}
                for row in self.view.rows}

    @rx.var
    def board(self) -> Board:
        return budget_board(SAMPLE, Filters(self.period, self.department, self.centre, self.basis, self.group))

    @rx.var
    def closing_chart(self) -> list[DisplayRow]:
        points = []
        for period in PERIODS:
            if period > self.period:
                break
            report = build_report(SAMPLE, Filters(period, self.department, self.centre, self.basis))
            if report.fiscal_year == self.view.fiscal_year and report.total is not None:
                points.append(Figures(date.fromisoformat(period + "-01").strftime("%b"),
                                      report.total.budget, report.total.actual, report.total.committed))
        scale = max((max(p.budget, p.actual, 0) for p in points), default=0)
        return [display(p, scale) for p in points]

    @rx.var
    def centres(self) -> list[str]:
        return sorted({r.centre for r in SAMPLE if r.closed
                       and (not self.department or r.department == self.department)})

    @rx.var
    def view(self) -> DashboardView:
        scope = Filters(self.period, self.department, self.centre, self.basis, self.group)
        report = build_report(SAMPLE, scope, self.selected)
        if report.total is None:
            blank = DisplayRow("", "—", "—", "—", "—", False, False, "0%", "0%")
            return DashboardView(report.fiscal_year, month_name(self.period) if self.period else "",
                                 False, "—", "", blank, [], [], [])
        total = report.total
        status = "over budget" if total.variance > 0 else "under budget" if total.variance < 0 else "on budget"
        scale = max(max(r.budget, r.actual, 0) for r in report.rows)
        return DashboardView(
            report.fiscal_year, month_name(self.period), True, number(abs(total.variance)), status,
            display(total), [display(r, scale) for r in report.rows],
            [display(r, monthly=True) for r in report.months], [display(r) for r in report.accounts],
        )

    @rx.event
    def change_period(self, value: str):
        if value in PERIODS:
            self.period = value

    @rx.event
    def change_department(self, value: str):
        if value == "" or value in DEPARTMENTS:
            self.department = value
            if self.centre not in self.centres:
                self.centre = ""

    @rx.event
    def change_centre(self, value: str):
        if value == "" or value in self.centres:
            self.centre = value

    @rx.event
    def change_basis(self, value: str):
        if value in BUDGETS:
            self.basis = value

    @rx.event
    def change_group(self, value: str):
        if value in GROUPS and self.group != value:
            self.group, self.selected = value, ""

    @rx.event
    def toggle_detail(self, label: str):
        if label == self.selected or any(row.label == label for row in self.view.rows):
            self.selected = "" if self.selected == label else label

    @rx.event
    def reset_filters(self):
        self.period, self.department, self.centre = LATEST, "", ""
        self.basis, self.group, self.selected = BUDGETS[0], "Category", ""


@dataclass
class Selection:
    department: str
    centre: str
    category: str
    account: str
    departments: list[str]
    centres: list[str]
    categories: list[str]
    accounts: list[str]


def explorer_selection(period, picks):
    year = next((r.fiscal_year for r in SAMPLE if r.closed and r.period == period), "")
    rows = [r for r in SAMPLE if r.closed and r.fiscal_year == year and r.period <= period]
    chosen, choices = [], []
    for field in ("department", "centre", "category", "account"):
        options = sorted({getattr(r, field) for r in rows})
        value = picks.get(field, "")
        if value not in options:
            value = ""
        if value:
            rows = [r for r in rows if getattr(r, field) == value]
        chosen.append(value)
        choices.append(options)
    return Selection(*chosen, *choices)


class ExplorerState(rx.State):
    choice: str = ""
    ordering: str = "Latest first"
    expanded: str = ""
    picks: dict[str, str] | None = None

    @rx.var
    def selection(self) -> Selection:
        q = self.router.url.query_parameters
        if self.picks is not None:
            return explorer_selection(q.get("period", ""), self.picks)
        initial = {"department": q.get("department", ""), "centre": q.get("centre", "")}
        if q.get("item") and q.get("group") in GROUPS:
            initial[GROUPS[q["group"]]] = q["item"]
        return explorer_selection(q.get("period", ""), initial)

    @rx.event
    def narrow(self, field: str, value: str):
        options = {"department": self.selection.departments, "centre": self.selection.centres,
                   "category": self.selection.categories, "account": self.selection.accounts}
        if field not in options or (value and value not in options[field]):
            return
        picks = {key: getattr(self.selection, key) for key in options}
        picks[field] = value
        self.picks = picks
        self.expanded = ""

    @rx.event
    def clear_scope(self):
        self.picks = {}
        self.expanded = ""

    @rx.event
    def toggle_record(self, transaction: str):
        if self.detail and any(r.transaction == transaction for r in self.detail.records):
            self.expanded = "" if transaction == self.expanded else transaction

    @rx.var
    def metric(self) -> str:
        return self.choice or self.router.url.query_parameters.get("metric", "actual")

    @rx.event
    def select_cost(self, committed: bool):
        self.choice = "committed" if committed else "actual"
        self.expanded = ""

    @rx.event
    def change_order(self, ordering: str):
        if ordering in ("Latest first", "Highest amount"):
            self.ordering = ordering

    @rx.var
    def detail(self) -> Exploration | None:
        q = self.router.url.query_parameters
        if q.get("period") not in PERIODS or q.get("group") not in GROUPS or q.get("basis") not in BUDGETS:
            return None
        filters = Filters(q["period"], q.get("department", ""), q.get("centre", ""), q["basis"], q["group"])
        item = q.get("item", "")
        if self.picks is not None and self.metric in ("actual", "committed"):
            s = self.selection
            group = "Account" if s.account else "Cost centre" if s.centre and not s.category else "Category"
            filters = Filters(q["period"], s.department, s.centre, q["basis"], group)
            item = s.account or s.category or s.centre
        return explore(SAMPLE, filters, item, self.metric, self.ordering == "Highest amount")
