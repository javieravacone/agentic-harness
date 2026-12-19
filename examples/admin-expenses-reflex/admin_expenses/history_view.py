"""The history tab inherits the overview's scope, not its grouping or chart mode."""

import reflex as rx

from .explorer import new_window
from .history import TrendCell, TrendRow
from .state import DashboardState as state

el = rx.el


def trend_controls():
    def mode(label, value):
        content = el.span("Compare", el.span(" months", class_name="compare-suffix")) if value == "compare" else label
        return el.button(content, type="button", on_click=state.change_trend_mode(value),
                         disabled=state.compare_from == "" if value == "compare" else False,
                         custom_attrs={"aria-pressed": state.trend_mode == value, "aria-label": label})

    return el.div(
        el.div(mode("Monthly", "monthly"), mode("Cumulative", "cumulative"),
               mode("Compare months", "compare"), class_name="view-switch", role="group",
               custom_attrs={"aria-label": "Spending view"}),
        el.label(el.input(type="checkbox"), "Show budgets", class_name="trend-toggle"),
        el.span("Scroll for earlier months", class_name="trend-scroll-note"),
        class_name="section-heading",
    )


def trend_cell(cell: rx.Var[TrendCell], total=False):
    values = el.div(el.strong(cell.actual, el.span("k CHF"), class_name="trend-actual"),
                    el.span("Budget ", el.span(cell.budget, "k CHF"), class_name="trend-budget"),
                    class_name="trend-values")
    if total:
        values = el.div(values, el.span(class_name="month-bar", custom_attrs={"aria-hidden": "true"}),
                        class_name="month-plot", style={"--height": cell.height, "--bottom": cell.bottom})
    return el.td(rx.cond(
        cell.href != "",
        new_window(cell.href, values, title=cell.description,
                   custom_attrs={"aria-label": cell.description}, class_name="trend-value",
                   style={} if total else {"background_color": cell.tint}),
        el.span("—", class_name="trend-missing", title="No data", custom_attrs={"aria-label": "No data"}),
    ))


def change_cell(row: rx.Var[TrendRow]):
    return rx.cond(state.trend_mode == "compare", el.td(row.change, class_name="trend-change"))


def trend_row(row: rx.Var[TrendRow]):
    return el.tr(el.th(row.label, scope="row"), rx.foreach(row.cells, lambda cell: trend_cell(cell)), change_cell(row))


def history_page(period_picker, scope_filters):
    trend = state.trend
    comparing = state.trend_mode == "compare"
    table = el.table(
        el.caption("Cost trend by category · CHF in thousands", class_name="sr-only"),
        el.thead(
            el.tr(el.td(el.strong(trend.total.label),
                        el.span(rx.cond(state.trend_mode == "cumulative", "Fiscal year to date", "Per month")),
                        role="rowheader"),
                  rx.foreach(trend.total.cells, lambda cell: trend_cell(cell, total=True)),
                  change_cell(trend.total), class_name="trend-totals"),
            el.tr(el.th("Category", scope="col"),
                  rx.foreach(trend.months, lambda month: el.th(month, scope="col")),
                  rx.cond(comparing, el.th("Change", scope="col"))),
        ),
        el.tbody(rx.foreach(trend.rows, trend_row)),
        class_name=rx.cond(comparing, "trend-matrix trend-compare", "trend-matrix"),
        style={"--month-count": trend.months.length(), "--zero": trend.zero},
    )
    return el.div(
        el.header(el.div(el.a("← Expense overview", href=state.permalink),
                         el.span("Synthetic data", class_name="sample-label"),
                         class_name="topline-inner"), class_name="topline"),
        el.main(
            el.div(el.div(el.h1("Cost trend"), el.p("1k CHF = 1,000 Swiss francs")),
                   period_picker, class_name="page-heading"),
            el.details(el.summary(el.strong("Report filters"), el.span(state.filter_summary)),
                       scope_filters, class_name="scope-controls"),
            el.section(
                trend_controls(),
                rx.cond(comparing, el.p(trend.summary, class_name="trend-summary", role="status")),
                rx.cond(state.trend_mode == "cumulative",
                        el.p("Each total starts with the first closed month of its fiscal year.",
                             class_name="trend-context")),
                rx.cond(trend.rows.length() > 0,
                        el.div(
                            el.div(table, class_name="trend-scroll-area", tab_index=0, role="region",
                                   custom_attrs={"aria-label": "Closed months by category"}),
                            el.p("Darker cells mean higher spending. A dash means no data. "
                                 "Select an amount to open its expenses in a new tab.", class_name="trend-guide"),
                        ),
                        el.p("No closed expenses match these filters.", class_name="empty-state", role="status")),
                class_name="surface trend-surface",
            ),
            class_name="workspace",
        ),
        el.button(type="button", hidden=True, on_click=state.open_history, custom_attrs={"data-restore-query": "true"}),
        rx.script(src="/report-nav.js"), class_name="expense-app cost-history",
        custom_attrs={"data-permalink": state.history_url},
    )
