import reflex as rx

from .analysis import METRICS, Allocation, Entry, Mark
from .state import DashboardState as S, ExplorerState as E

el = rx.el


def switch(first, second, active, handler):
    def option(label, value):
        return el.button(label, type="button", on_click=handler(value),
                         custom_attrs={"aria-pressed": active == value})

    return el.div(option(first, False), option(second, True), class_name="view-switch")


def new_window(href, *content, **props):
    return el.a(*content, href=href, target="_blank", rel="noopener noreferrer", **props)


def stack(row):
    return el.div(
        el.i(class_name="reserved", style={"transform": "scaleX(" + row.used_width + ")"}),
        el.i(class_name="used", style={"transform": "scaleX(" + row.actual_width + ")"}),
        rx.cond(row.budget != "—", el.i(class_name="plan-mark",
                                       style={"transform": "translateX(" + row.budget_mark + ")"})),
        class_name="allocation-track", custom_attrs={"aria-hidden": "true"},
    )


def allocation(row: rx.Var[Allocation]):
    return new_window(
        row.href,
        el.strong(row.label, el.span(" ↗", custom_attrs={"aria-hidden": "true"})),
        el.div(stack(row),
               el.small(row.actual, " actual · ", row.committed, " open · ", row.budget, " plan")),
        el.div(el.div(el.i(style={"width": row.balance_width}), class_name="balance-track"),
               el.b(row.available), class_name=rx.cond(row.shortfall, "balance deficit", "balance")),
        class_name="allocation", title="Open expense in a new tab",
    )


def headlines():
    return el.div(*[
        new_window(S.board.links[key], el.span(label, el.i("↗", custom_attrs={"aria-hidden": "true"})),
                   el.strong(getattr(S.board.total, key), key=getattr(S.board.total, key)),
                   el.small(note), class_name="reading " + key,
                   title="Open " + label.lower() + " in a new tab")
        for (key, label), note in zip(METRICS.items(), ("CHF · Full fiscal year", "CHF · Year to date",
                                                      "CHF · Open at close", "CHF · After commitments"))
    ], class_name="allocation-totals")


def budget():
    return el.section(
        el.div(el.h2("Budget availability"), el.span("CHF · Annual plan less actual and open costs"),
               class_name="section-heading"),
        el.div(el.b(S.group), el.div(el.i(class_name="used"), "Actual", el.i(class_name="reserved"),
                                     "Open", el.i(class_name="plan-key"), "Annual budget"),
               el.b("Available CHF"), class_name="allocation-head"),
        rx.foreach(S.board.rows, allocation),
        el.p("Select an expense to open its analysis in a new tab. Negative availability means the plan is exceeded.",
             class_name="finding"), class_name="budget-board surface",
    )


def rank(mark: rx.Var[Mark]):
    return el.div(el.div(el.span(mark.label), el.b(mark.value)),
                  el.div(el.i(class_name="rank-fill", style={"transform": "scaleX(" + mark.size + ")"}),
                         class_name="rank-track"), class_name="ranking")


def rankings(title, rows):
    return el.section(el.h3(title), rx.cond(E.detail.total == "—", el.p("Incomplete snapshot"),
                                           rx.foreach(rows, rank)), class_name="rank-group")


def month(mark: rx.Var[Mark]):
    return el.div(rx.cond(mark.value != "—", el.i(style={"bottom": mark.size})),
                  el.div(el.span(mark.label), el.b(mark.value)), class_name="month-point")


def entry(row: rx.Var[Entry]):
    return el.tr(el.th(row.period, scope="row"), el.td(row.account), el.td(row.party),
                 el.td(row.currency), el.td(el.b(row.value)))


def plan_row(row: rx.Var[Allocation]):
    return el.tr(el.th(new_window(row.href, row.label, " ↗"), scope="row"), el.td(row.budget),
                 el.td(row.actual), el.td(row.committed),
                 el.td(el.b(row.available), class_name=rx.cond(row.shortfall, "over", "")))


def plan_detail():
    board = E.detail.plan
    return el.div(
        el.div(el.h1(E.detail.label), el.p(E.detail.scope), class_name="page-heading"),
        el.section(el.h2("CHF ", E.detail.total, class_name="explorer-total"),
                   el.p(rx.cond(E.metric == "budget", "Full-year allocations with the selected budget basis.",
                                "Annual budget less year-to-date actual cost and open commitments.")),
                   el.div(stack(board.total),
                          el.div(el.span(el.i(class_name="used"), "Actual · ", board.total.actual),
                                 el.span(el.i(class_name="reserved"), "Committed · ", board.total.committed),
                                 el.span("Available · ", board.total.available),
                                 el.span("Annual budget · ", board.total.budget), class_name="plan-values"),
                          class_name="plan-summary"),
                   el.div(el.table(el.thead(el.tr(*[el.th(h, scope="col") for h in
                                                    ("Expense", "Annual budget", "Actual", "Committed", "Available")])),
                                   el.tbody(rx.foreach(board.rows, plan_row))),
                          class_name="table-scroll", tab_index=0, role="region",
                          custom_attrs={"aria-label": "Annual allocations in CHF"}),
                   class_name="surface entry-list"),
        class_name="explorer",
    )


def explorer():
    detail = E.detail
    committed = E.metric == "committed"
    return el.div(
        el.header(el.div(el.a("← Expense overview", href="/"), el.span("Synthetic data", class_name="sample-label"),
                         class_name="topline-inner"), class_name="topline"),
        el.main(rx.cond(detail, rx.cond((E.metric == "budget") | (E.metric == "available"), plan_detail(),
            el.div(
                el.div(el.div(el.h1(detail.label), el.p(detail.scope)),
                       switch("Actual cost", "Committed cost", committed, E.select_cost), class_name="page-heading"),
                el.section(
                    el.div(el.div(el.p(rx.cond(committed, "Open at month end", "Actual year to date")),
                                  el.h2("CHF ", detail.total, class_name="explorer-total")),
                           el.p(rx.cond(committed, "Monthly balances are not added together.",
                                        "Monthly spending, not cumulative.")), class_name="section-heading"),
                    el.div(el.div(el.h3("Cost by month · CHF"),
                                  el.div(el.svg(el.path(d=detail.path, fill="none", stroke="currentColor",
                                                        stroke_width="3", vector_effect="non-scaling-stroke"),
                                                view_box="0 0 300 100", preserve_aspect_ratio="none",
                                                custom_attrs={"aria-hidden": "true"}),
                                         rx.foreach(detail.months, month), class_name="trend-plot"),
                                  class_name="trend"),
                           el.div(rankings("By account", detail.accounts), rankings("By party", detail.parties),
                                  rankings("By currency", detail.currencies), class_name="rank-groups"),
                           class_name="explorer-charts", key=E.metric),
                    class_name="surface explorer-chart"),
                el.section(el.div(el.h2(rx.cond(committed, "Open balances", "Expense records")),
                                  el.label("Sort by", el.select(el.option("Latest first"), el.option("Highest amount"),
                                                               value=E.ordering, on_change=E.change_order),
                                           class_name="field"), class_name="section-heading"),
                           el.p("Synthetic account-month records. Party and currency are illustrative. All amounts in CHF.",
                                class_name="finding"),
                           el.div(el.table(el.thead(el.tr(*[el.th(h, scope="col") for h in
                                                       ("Period", "Account", "Party", "Currency", "CHF amount")])),
                                           el.tbody(rx.foreach(detail.records, entry))), class_name="table-scroll",
                                  tab_index=0, role="region", custom_attrs={"aria-label": "Expense records"}),
                           class_name="surface entry-list"),
                class_name="explorer")),
            el.section(el.h2("No matching expense"), el.p("Open a row from the expense overview."),
                       class_name="surface", role="status")), class_name="workspace"),
        class_name="expense-app",
    )
