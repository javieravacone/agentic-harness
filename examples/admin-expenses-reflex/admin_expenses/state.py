"""Translate the report into display values. Components never add financial amounts."""

from dataclasses import asdict, dataclass
from datetime import date
from urllib.parse import urlencode

import reflex as rx

from .analysis import MEASURES, Board, Exploration, budget_board, destination, explore, export_records, variance_note
from .history import Trend, TrendRow, build_trend
from .records import HEADERS, RecordQuery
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
    ready: bool = False

    @rx.event
    def restore(self):
        q = self.router.url.query_parameters
        self.reset_filters()
        self.change_period(q.get("period", ""))
        self.change_department(q.get("department", ""))
        self.change_centre(q.get("centre", ""))
        self.change_basis(q.get("basis", ""))
        self.change_group(q.get("group", ""))
        self.show_budget = q.get("chart") != "spending"
        if q.get("selected"):
            self.toggle_detail(q["selected"])
        self.ready = True

    @rx.var
    def permalink(self) -> str:
        if not self.ready:
            return ""
        values = {"period": self.period, "department": self.department, "centre": self.centre,
                  "basis": self.basis, "group": self.group, "selected": self.selected,
                  "chart": "" if self.show_budget else "spending"}
        return "/?" + urlencode({k: v for k, v in values.items() if v})

    @rx.var
    def filter_summary(self) -> str:
        return " / ".join(filter(None, (self.department, self.centre, self.basis)))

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

    # The history route reuses the report filters in its own tab. Do not build
    # a matrix when the user is working in the overview.
    trend_mode: str = ""
    trend_start: str = ""

    @rx.event
    def open_history(self):
        self.restore()
        query = self.router.url.query_parameters
        self.trend_start = query.get("from", "")
        self.change_trend_mode(query.get("mode", "monthly"))

    @rx.var
    def earlier_months(self) -> list[dict[str, str]]:
        return [{"value": p, "label": month_name(p)} for p in reversed(PERIODS) if p < self.period]

    @rx.var
    def compare_from(self) -> str:
        if self.trend_start in PERIODS and self.trend_start < self.period:
            return self.trend_start
        return self.earlier_months[0]["value"] if self.earlier_months else ""

    @rx.event
    def change_trend_start(self, period: str):
        if period in PERIODS and period < self.period:
            self.trend_start = period

    @rx.event
    def change_trend_mode(self, mode: str):
        if mode == "compare" and self.compare_from:
            self.trend_mode = "compare"
        else:
            self.trend_mode = "cumulative" if mode == "cumulative" else "monthly"

    @rx.var
    def history_url(self) -> str:
        if not self.trend_mode:
            return ""
        params = {"mode": self.trend_mode}
        if self.trend_mode == "compare":
            params["from"] = self.compare_from
        return "/history" + self.permalink + "&" + urlencode(params)

    @rx.var
    def trend(self) -> Trend:
        if not self.trend_mode:
            return Trend([], [], TrendRow("Total", []))
        scope = Filters(self.period, self.department, self.centre, self.basis)
        return build_trend(SAMPLE, scope, cumulative=self.trend_mode == "cumulative",
                           compare_from=self.compare_from if self.trend_mode == "compare" else "")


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
    """The URL is the investigation: browser history and fresh tabs use the same projection."""

    params: dict[str, str] = {}

    @rx.event
    def restore(self):
        self.params = {}

    @rx.var
    def current(self) -> dict[str, str]:
        return self.params or dict(self.router.url.query_parameters)

    @rx.var
    def permalink(self) -> str:
        return "/expense?" + urlencode(self.params) if self.params else ""

    @rx.var
    def selection(self) -> Selection:
        q = self.current
        initial = {key: q.get(key, "") for key in ("department", "centre", "category", "account")}
        if q.get("item") and q.get("group") in GROUPS:
            initial[GROUPS[q["group"]]] = q["item"]
        return explorer_selection(q.get("period", ""), initial)

    @rx.var
    def query(self) -> RecordQuery:
        q = self.current
        page = q.get("page", "1")
        return RecordQuery(
            month=q.get("month", ""), currency=q.get("currency", ""), party=q.get("party", ""),
            search=q.get("search", ""), minimum=q.get("minimum", ""), maximum=q.get("maximum", ""),
            trend="cumulative" if q.get("trend") == "cumulative" else "monthly",
            order=q["order"] if q.get("order", "").removeprefix("-") in HEADERS else "-period",
            page=int(page) if page.isdecimal() and len(page) <= 7 else 1,
        )

    @rx.var
    def expanded(self) -> str:
        return self.current.get("record", "")

    @rx.var
    def unit(self) -> str:
        return self.current.get("unit", "")

    @rx.event
    def toggle_unit(self, name: str):
        self._navigate(unit="" if name == self.unit else name, record=self.expanded)

    @rx.var
    def metric(self) -> str:
        return self.current.get("metric", "actual")

    @rx.var
    def overview_url(self) -> str:
        values = {k: self.current.get(k) for k in ("period", "basis", "group", "department", "centre")}
        return "/?" + urlencode({k: v for k, v in values.items() if v})

    @rx.var
    def cost_label(self) -> str:
        period = self.query.month or self.current.get("period")
        if period not in PERIODS:
            return "Selection"
        if self.metric == "committed":
            return "Open at " + month_name(period) + " close"
        return "Actual · " + month_name(period) if self.query.month else "Actual year to date"

    @rx.var
    def context_label(self) -> str:
        period = self.current.get("period")
        if period not in PERIODS:
            return ""
        return (month_name(period) + " close" if self.metric == "committed" else "Full YTD") + " · CHF "

    def _navigate(self, **changes):
        q = self.current
        options = {"period": q["period"], "basis": q["basis"], "group": q["group"], "metric": self.metric}
        for key in ("department", "centre", "category", "account"):
            options[key] = getattr(self.selection, key)
        options.update(asdict(self.query))
        if "record" not in changes:
            options["page"] = 1
        if "department" not in changes:
            options["unit"] = self.unit
        options.update(changes)
        defaults = asdict(RecordQuery())
        self.params = {k: str(v) for k, v in options.items() if v and defaults.get(k) != v}

    @rx.event
    def narrow(self, field: str, value: str):
        options = {"department": self.selection.departments, "centre": self.selection.centres,
                   "category": self.selection.categories, "account": self.selection.accounts}
        if field not in options or (value and value not in options[field]):
            return
        updated = explorer_selection(self.current["period"],
                                     {**{k: getattr(self.selection, k) for k in options}, field: value})
        return self._navigate(**{k: getattr(updated, k) for k in options})

    @rx.event
    def clear_scope(self):
        return self._navigate(department="", centre="", category="", account="", **asdict(RecordQuery()))

    @rx.event
    def toggle_record(self, transaction: str):
        if self.detail and any(r.transaction == transaction for r in self.detail.records):
            return self._navigate(record="" if transaction == self.expanded else transaction)

    @rx.event
    def select_cost(self, committed: bool):
        return self._navigate(metric="committed" if committed else "actual")

    @rx.event
    def change_order(self, order: str):
        if order.removeprefix("-") in HEADERS:
            return self._navigate(order=order)

    @rx.event
    def change_page(self, page: int):
        if self.detail and 1 <= page <= self.detail.pages:
            return self._navigate(page=page)

    @rx.event
    def filter_records(self, field: str, value: str | float):
        if field in ("month", "currency", "party", "search", "minimum", "maximum", "trend"):
            return self._navigate(**{field: str(value)[:120]})

    @rx.event
    def clear_records(self):
        return self._navigate(month="", currency="", party="", search="", minimum="", maximum="")

    def _scope(self):
        q = self.current
        s = self.selection
        group = "Account" if s.account else "Category" if s.category else q["group"]
        item = s.account or s.category or (s.centre if group == "Cost centre" else "")
        return Filters(q["period"], s.department, s.centre, q["basis"], group), item

    @rx.event
    def download(self):
        if self.metric in ("actual", "committed") and self.detail and self.detail.count and self.detail.total != "—":
            filters, item = self._scope()
            data = export_records(SAMPLE, filters, item, self.metric, self.query)
            return rx.download(data=data, filename=f"{self.metric}-{filters.period}.csv")

    @rx.var
    def detail(self) -> Exploration | None:
        q = self.current
        if q.get("period") not in PERIODS or q.get("group") not in GROUPS or q.get("basis") not in BUDGETS:
            return None
        if q.get("item") and getattr(self.selection, GROUPS[q["group"]]) != q["item"]:
            return None
        for key in ("department", "centre", "category", "account"):
            if q.get(key) and q[key] != getattr(self.selection, key):
                return None
        filters, item = self._scope()
        return explore(SAMPLE, filters, item, self.metric, query=self.query)
