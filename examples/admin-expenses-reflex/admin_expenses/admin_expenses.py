import reflex as rx

from .explorer import budget, explorer, headlines, new_window, switch
from .history_view import history_page
from .report import BUDGETS, GROUPS
from .state import DEPARTMENTS, PERIODS, DashboardState as S, DisplayRow, ExplorerState, month_name


el = rx.el


def choice(value: str, label: str | None = None):
    return el.option(label if label is not None else value, value=value)


def field(label, value, handler, *options):
    return el.label(el.span(label), el.select(*options, value=value, on_change=handler), class_name="field")


def filters():
    return el.section(
        field("Department", S.department, S.change_department,
              choice("", "All departments"), *[choice(d) for d in DEPARTMENTS]),
        field("Cost centre", S.centre, S.change_centre, choice("", "All cost centres"),
              rx.foreach(S.centres, lambda value: el.option(value, value=value))),
        field("Budget basis", S.basis, S.change_basis, *[choice(b) for b in BUDGETS]),
        el.button("Reset filters", type="button", on_click=S.reset_filters, class_name="quiet-button"),
        class_name="filters", custom_attrs={"aria-label": "Report filters"},
    )


def position():
    return el.p(
        "Actual spending is ",
        el.strong(rx.cond(S.view.position_label == "on budget", "on budget",
                          "CHF " + S.view.position_amount + " " + S.view.position_label)),
        " for the selected period.", class_name="finding",
    )


def close_point(point: rx.Var[DisplayRow]):
    return el.div(
        el.div(el.span(point.label, class_name="point-label"), el.b(point.actual), class_name="point-value"),
        el.div(rx.cond(point.show_plot, rx.fragment(
            el.i(class_name="period-actual", style={"transform": "scaleY(" + point.actual_width + ")"}),
            el.i(class_name="period-budget", style={"transform": "translateY(-" + point.budget_mark + ")"}),
        )), class_name="period-bars"),
        el.div(el.span("Budget"), el.b(point.budget), el.span("Variance"), el.b(point.variance),
               class_name="point-inspector", custom_attrs={"aria-hidden": "true"}),
        class_name="close-point chart-inspect", tab_index=0, role="group",
        custom_attrs={"aria-label": point.label + ": CHF " + point.actual + " actual, " + point.budget
                      + " budget, variance " + point.variance},
    )


def closing():
    lead = S.view.rows[0]
    return el.section(
        el.div(el.div(el.div(el.h2("Spending trajectory"), el.p("Cumulative spending at each fiscal close · CHF")),
                      el.p(el.i(), "Actual", el.i(), "Budget", class_name="close-key"), class_name="chart-heading"),
               el.div(rx.foreach(S.closing_chart, close_point), class_name="close-plot"),
               rx.cond(lead.over,
                       el.div(el.span("Largest overspend"), el.strong(lead.label, " · CHF ", lead.variance),
                              new_window(S.expense_links[lead.label]["variance"], "View detail"),
                              class_name="attention"),
                       el.p("No group is over budget at this close.", class_name="attention")),
               class_name="close-graph"),
        el.div(el.h2("Actual expenditure"), el.p(el.small("CHF"),
               el.span(S.view.total.actual, key=S.view.total.actual, class_name="amount-reading"), class_name="close-value"),
               el.p(rx.cond(S.view.position_label == "on budget", "On budget",
                            "CHF " + S.view.position_amount + " " + S.view.position_label), class_name="balance-note"),
               el.dl(el.div(el.dt("Budget YTD"), el.dd(S.view.total.budget)),
                     el.div(el.dt("Open commitments"), el.dd(S.view.total.committed)), class_name="close-ledger"),
               class_name="close-reading"),
        class_name="closing", id="overview", custom_attrs={"aria-label": "Period close in Swiss francs"},
    )


def detail_table(rows, first_heading, monthly=False):
    def row(item: rx.Var[DisplayRow]):
        return el.tr(el.th(item.label, scope="row"), el.td(item.budget), el.td(item.actual), el.td(item.committed))

    return el.table(
        el.caption("Monthly activity" if monthly else "Accounts in this group", class_name="sr-only"),
        el.thead(el.tr(*[el.th(t, scope="col") for t in (first_heading, "Budget", "Actual", "Open at close")])),
        el.tbody(rx.foreach(rows, row)), class_name="detail-table",
    )


def detail_panel():
    return el.section(
        el.h3(S.selected),
        el.p("Monthly activity in CHF. Budget and actual are for each month, not cumulative."),
        detail_table(S.view.months, "Period", monthly=True),
        rx.cond(
            S.group != "Account",
            el.details(el.summary("Accounts in this group (YTD)"), detail_table(S.view.accounts, "Account")),
        ),
        class_name="detail-panel",
    )


def plot(row: rx.Var[DisplayRow]):
    return rx.cond(
        row.show_plot,
        el.span(el.span(class_name="actual-bar", style={"width": row.actual_width}),
                el.span(class_name="budget-mark", style={"inset_inline_start": row.budget_mark}),
                class_name="compare", custom_attrs={"aria-hidden": "true"}),
    )


def breakdown_row(row: rx.Var[DisplayRow]):
    active = S.selected == row.label
    links = S.expense_links[row.label]

    def cell(content, class_name="", metric="actual"):
        return el.td(new_window(links[metric], content, tab_index=-1 if metric == "actual" else 0,
                                class_name="expense-link", title="Open in a new tab"), class_name=class_name)

    return rx.fragment(
        el.tr(
            el.th(
                el.button(
                    el.span(rx.cond(active, "−", "+"), class_name="disclosure", custom_attrs={"aria-hidden": "true"}),
                    on_click=S.toggle_detail(row.label), type="button", class_name="group-button",
                    custom_attrs={"aria-expanded": active, "aria-label": "Monthly detail: " + row.label},
                ),
                new_window(links["actual"], row.label, class_name="expense-label", title="Open expense in a new tab"),
                scope="row",
            ),
            cell(el.span(plot(row), el.span("Open expense", class_name="sr-only")), "measure-column"),
            cell(row.budget, metric="ytd"), cell(row.actual),
            cell(el.span(el.span(row.variance), el.small(row.note, class_name="variance-note")),
                 rx.cond(row.over, "over", ""), "variance"),
            cell(row.committed, metric="committed"),
            class_name=rx.cond(active, "selected-row", ""),
        ),
        rx.cond(active, el.tr(el.td(detail_panel(), col_span=6, class_name="detail-cell"))),
    )


def breakdown():
    return el.section(
        el.div(
            el.div(el.h2("Expense breakdown"), el.p("Use the chevron to see monthly activity.", class_name="finding")),
            field("Group by", S.group, S.change_group, *[choice(k) for k in GROUPS]), class_name="section-heading",
        ),
        el.div(
            el.span(el.i(class_name="legend-actual"), "Actual"),
            el.span(el.i(class_name="legend-budget"), "Budget"),
            el.span("Amounts in CHF · Largest overspends first", class_name="legend-note"), class_name="legend",
        ),
        el.p("Scroll across the table to see all measures.", class_name="scroll-hint"),
        el.div(
            el.table(
                el.caption("Fiscal year to date in CHF. Variance is actual minus budget.", class_name="sr-only"),
                el.thead(el.tr(*[el.th(t, scope="col") for t in
                                 (S.group, "Actual vs budget", "Budget YTD", "Actual YTD", "Variance", "Open commitments")])),
                el.tbody(rx.foreach(S.view.rows, breakdown_row)),
                el.tfoot(el.tr(el.th("Total", scope="row"), el.td(), el.td(S.view.total.budget),
                               el.td(S.view.total.actual), el.td(S.view.total.variance), el.td(S.view.total.committed))),
                class_name="matrix",
            ),
            class_name="table-scroll", role="region", tab_index=0, custom_attrs={"aria-label": "Budget breakdown table"},
        ),
        class_name="breakdown", id="breakdown",
    )


def methodology():
    return el.details(
        el.summary("How are these figures calculated?"),
        el.dl(
            el.dt("Budget and actual"), el.dd("Sum of monthly amounts in the selected fiscal year through the closed period. "
                                              "The sample revised budget is the original budget plus transfers."),
            el.dt("Annual budget"), el.dd("Illustrative full-year allocations, plus transfers through the selected "
                                           "close when that basis is selected. This is not the year-to-date budget."),
            el.dt("Available budget"), el.dd("Annual budget minus actual spending to date and open commitments at close. "
                                              "A negative balance means that the annual plan has been exceeded."),
            el.dt("Variance"), el.dd("Actual minus budget. A positive value means spending is over budget. "
                                    "Commitments are not included."),
            el.dt("Open commitments"), el.dd("Outstanding at the selected month end, not a sum of past balances. "
                                             "A dash means a snapshot is missing; zero is a reported amount."),
        ), class_name="methodology", id="calculations",
    )


def index():
    return el.div(
        el.header(el.div(el.div(el.span(class_name="ledger-glyph", custom_attrs={"aria-hidden": "true"}),
                                "Cost reporting", class_name="identity"),
                         el.nav(el.a("Overview", href="#report"), rx.cond(S.view.has_data, el.a("Breakdown", href="#breakdown")),
                                el.a("Method", href="#calculations"), custom_attrs={"aria-label": "Report sections"}),
                         el.div(new_window("/history" + S.permalink, "Cost trend", class_name="history-link",
                                           title="Open cost trend in a new tab"),
                                el.span("Synthetic data", class_name="sample-label"), class_name="history-tools"),
                         class_name="topline-inner"), class_name="topline"),
        el.main(
            el.div(el.div(el.h1("Administrative expenses"),
                          (el.p("Fiscal year ", S.view.fiscal_year, " · Closed-period report")
                           if PERIODS else el.p("No closed accounting periods are available."))),
                   *([field("Through period", S.period, S.change_period,
                            *[choice(p, month_name(p)) for p in reversed(PERIODS)])] if PERIODS else []),
                   class_name="page-heading", id="report"),
            el.details(el.summary(el.strong("Report filters"), el.span(S.filter_summary)),
                filters(), class_name="scope-controls"),
            rx.cond(S.view.has_data, rx.fragment(
                headlines(),
                el.div(switch("Spending trajectory", "Budget availability", S.show_budget, S.select_budget),
                       el.small("Expense details open in a new tab."),
                       class_name="report-modes"),
                rx.cond(S.show_budget, budget(), closing()), breakdown()),
                    el.section(el.h2("No expenses match these filters" if PERIODS else "Waiting for the first close"),
                               el.p("Change the period or clear the filters to see the sample report." if PERIODS else
                                    "The report will show expenses when a closed period is available."),
                               *([el.button("Clear filters", type="button", on_click=S.reset_filters, class_name="quiet-button")]
                                 if PERIODS else []),
                               class_name="empty-state", role="status")),
            methodology(),
            class_name="workspace",
        ), el.button(type="button", hidden=True, on_click=S.restore, custom_attrs={"data-restore-query": "true"}),
        rx.script(src="/report-nav.js"), class_name="expense-app", custom_attrs={"data-permalink": S.permalink},
    )


def history():
    picker = rx.cond(
        S.trend_mode == "compare",
        el.div(field("From month", S.compare_from, S.change_trend_start,
                     rx.foreach(S.earlier_months, lambda p: el.option(p["label"], value=p["value"]))),
               field("To month", S.period, S.change_period,
                     *[choice(p, month_name(p)) for p in reversed(PERIODS[1:])]),
               class_name="trend-periods"),
        field("Through period", S.period, S.change_period,
              *[choice(p, month_name(p)) for p in reversed(PERIODS)]),
    ) if PERIODS else None
    return history_page(picker, filters())


app = rx.App(stylesheets=["/ledger.css", "/explorer.css", "/history.css"])
app.add_page(index, route="/", title="Administrative expenses | Cost reporting", on_load=S.restore,
             description="Explore year-to-date expenses, budget variance and open commitments using synthetic data.")
app.add_page(explorer, route="/expense", title="Expense analysis | Cost reporting", on_load=ExplorerState.restore)
app.add_page(history, route="/history", title="Cost trend | Cost reporting", on_load=S.open_history)
