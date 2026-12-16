import reflex as rx

from .analysis import MEASURES, METRICS, Allocation, CurrencyMark, Division, Entry, Mark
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
    return el.div(
        new_window(row.links["actual"], el.strong(row.label, el.span(" ↗", custom_attrs={"aria-hidden": "true"})),
                   title="Open actual costs in a new tab"),
        el.div(stack(row),
               el.small(new_window(row.links["actual"], row.actual, " actual"), " · ",
                        new_window(row.links["committed"], row.committed, " open"), " · ",
                        new_window(row.links["budget"], row.budget, " plan"))),
        new_window(row.links["available"],
                   el.div(el.i(style={"width": row.balance_width}), class_name="balance-track"),
                   el.b(row.available, rx.cond(row.shortfall, el.small("Shortfall"))),
                   title="Reconcile available budget", class_name=rx.cond(row.shortfall, "balance deficit", "balance")),
        class_name="allocation",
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


def currency_rank(mark: rx.Var[CurrencyMark]):
    return el.div(
        el.div(el.b(mark.label), el.span(mark.percentage), el.b("CHF ", mark.value)),
        el.div(el.i(class_name="rank-fill", style={"transform": "scaleX(" + mark.size + ")"}),
               class_name="rank-track"),
        el.small(mark.label, " ", mark.original, " original"), class_name="ranking currency-rank",
    )


def month(mark: rx.Var[Mark]):
    return el.div(rx.cond(mark.value != "—", el.i(style={"bottom": mark.size})),
                  el.div(el.span(mark.label), el.b(mark.value)), class_name="month-point")


def entry(row: rx.Var[Entry]):
    opened = E.expanded == row.transaction
    panel_id = "record-" + row.transaction
    invoice = rx.cond(row.invoice != "",
                      new_window("about:blank", "PDF ↗", class_name="invoice-link",
                                 title="Demo link only · No PDF available",
                                 custom_attrs={"aria-label": row.invoice + " · Demo link opens a blank tab"}),
                      el.span("—", title="No invoice for open commitments"))
    return rx.fragment(
        el.tr(
            el.td(row.ledger),
            el.th(el.button(el.span(class_name="disclosure", custom_attrs={"aria-hidden": "true"}),
                            row.transaction, type="button", class_name="group-button",
                            custom_attrs={"aria-expanded": opened, "aria-controls": panel_id},
                            on_click=E.toggle_record(row.transaction)), scope="row"),
            el.td(row.period), el.td(row.party), el.td(row.description), el.td(invoice),
            el.td(row.currency, " ", row.original), el.td(el.b(row.value)),
            class_name=rx.cond(opened, "record-line is-open", "record-line"),
        ),
        rx.cond(opened, el.tr(el.td(
            el.div(el.dl(*[el.div(el.dt(label), el.dd(value)) for label, value in (
                ("General ledger", row.ledger), ("Period", row.period), ("Account", row.account),
                ("Department", row.department), ("Cost centre", row.centre),
                ("Party name", row.party), ("Description", row.description),
                ("Invoice", rx.cond(row.invoice != "", row.invoice, "Not invoiced")),
                ("Original amount", row.currency + " " + row.original),
                ("Sample exchange rate", "1 " + row.currency + " = " + row.rate + " CHF"),
                ("Total amount", "CHF " + row.value),
            )]), id=panel_id, class_name="invoice-detail"),
            col_span=8, class_name="record-panel"))),
    )


def records_table():
    return el.div(el.table(
        el.thead(el.tr(*[el.th(h, scope="col") for h in (
            "General ledger", "Transaction", "Period", "Party name", "Description",
            "Invoice", "Original amount", "Total amount (CHF)",
        )])),
        el.tbody(rx.foreach(E.detail.records, entry)),
        el.tfoot(el.tr(el.th("Total amount", col_span=7, scope="row"), el.td(E.detail.total))),
        class_name="records-table"),
        class_name="table-scroll", tab_index=0, role="region", custom_attrs={"aria-label": "Expense records"})


def amount_link(row, key):
    return new_window(row.links[key], getattr(row, key), title="Open " + MEASURES[key].lower(),
                      custom_attrs={"aria-label": row.label + " · " + MEASURES[key] + " · CHF " + getattr(row, key)})


def plan_row(row: rx.Var[Allocation]):
    return el.tr(el.th(new_window(row.links[E.metric], row.label, " ↗"), scope="row"),
                 *[el.td(amount_link(row, key)) for key in ("budget", "ytd", "actual")],
                 el.td(amount_link(row, "variance"), el.small(row.variance_note, class_name="variance-note"),
                       class_name=rx.cond(row.over, "over", "")),
                 el.td(amount_link(row, "committed")),
                 el.td(amount_link(row, "available"), class_name=rx.cond(row.shortfall, "over", "")))


def unit_row(row, heading, css):
    return el.div(heading, amount_link(row, "budget"),
                  el.div(el.i(style={"width": row.actual_width}), amount_link(row, "actual"), class_name="unit-actual"),
                  amount_link(row, "committed"),
                  el.b(amount_link(row, "available"), class_name=rx.cond(row.shortfall, "over", "")),
                  class_name="unit-grid " + css)


def centre_row(row: rx.Var[Allocation]):
    return unit_row(row, el.span(row.label), "centre-row")


def division(group: rx.Var[Division]):
    return el.details(el.summary(unit_row(group.total, el.strong(group.total.label), "department-row")),
                      rx.foreach(group.centres, centre_row))


def comparison():
    return el.section(
        el.h2("Departments and cost centres"),
        el.p("Fiscal year through the selected close · CHF. Expand a department to compare centres."),
        el.div(el.div(*[el.span(name) for name in ("Department", "Annual plan", "Actual", "Committed", "Available")],
                      class_name="unit-grid unit-head"), rx.foreach(E.detail.divisions, division),
               class_name="table-scroll", role="region", tab_index=0,
               custom_attrs={"aria-label": "Compare departments and cost centres"}),
        class_name="surface unit-comparison", id="comparison",
    )


def plan_detail():
    board = E.detail.plan
    total = board.total

    def line(key):
        return el.div(el.dt(MEASURES[key]), el.dd(amount_link(total, key)),
                      class_name=rx.cond(E.metric == key, "current-measure", ""))

    return el.div(
        el.div(el.div(el.h1(E.detail.label), el.p(E.detail.scope)), class_name="page-heading"),
        el.section(el.div(
            el.div(el.p(rx.Var.create(MEASURES)[E.metric]),
                   el.h2("CHF ", E.detail.total, class_name="explorer-total"),
                   el.p(rx.cond((E.metric == "variance") | (E.metric == "ytd"),
                                "Actual less budget to date · " + total.variance_note,
                                "Annual plan less actual spending and outstanding commitments.")),
                   el.div(stack(total), el.div(el.span(el.i(class_name="used"), "Actual"),
                          el.span(el.i(class_name="reserved"), "Committed"), el.span("│ Annual plan"),
                          class_name="plan-values"), class_name="plan-summary")),
            el.dl(*[line(k) for k in ("budget", "actual", "remaining", "committed", "available", "ytd", "variance")]),
            class_name="reconciliation"), class_name="surface"),
        comparison(),
        el.section(el.h2("Allocation details · CHF"),
                   el.div(el.table(el.thead(el.tr(*[el.th(h, scope="col") for h in
                                                    ("Expense", "Annual plan", "Budget YTD", "Actual", "Variance",
                                                     "Committed", "Available")])),
                                   el.tbody(rx.foreach(board.rows, plan_row))),
                          class_name="table-scroll", tab_index=0, role="region",
                          custom_attrs={"aria-label": "Annual allocations in CHF"}),
                   class_name="surface entry-list"),
        class_name="explorer",
    )


def detail_filters():
    def selector(label, key, current, choices, placeholder):
        return el.label(el.span(label),
                        el.select(el.option(placeholder, value=""),
                                  rx.foreach(choices, lambda value: el.option(value, value=value)),
                                  value=current, on_change=lambda value: E.narrow(key, value)),
                        class_name="field")

    s = E.selection
    return el.section(
        selector("Department", "department", s.department, s.departments, "All departments"),
        selector("Cost centre", "centre", s.centre, s.centres, "All cost centres"),
        selector("Category", "category", s.category, s.categories, "All categories"),
        selector("Account", "account", s.account, s.accounts, "All accounts"),
        el.button("Clear filters", type="button", on_click=E.clear_scope, class_name="quiet-button"),
        class_name="detail-filters", custom_attrs={"aria-label": "Expense filters"},
    )


def explorer():
    detail = E.detail
    committed = E.metric == "committed"
    return el.div(
        el.header(el.div(el.a("← Expense overview", href="/"), el.span("Synthetic data", class_name="sample-label"),
                         class_name="topline-inner"), class_name="topline"),
        el.main(rx.cond(detail, rx.cond(detail.plan, plan_detail(),
            el.div(
                el.div(el.div(el.h1(detail.label), el.p(detail.scope)),
                       switch("Actual cost", "Committed cost", committed, E.select_cost), class_name="page-heading"),
                detail_filters(),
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
                                  el.section(el.h3("By currency"),
                                             rx.cond(detail.total == "—", el.p("Incomplete snapshot"),
                                                     rx.foreach(detail.currencies, currency_rank)),
                                             class_name="rank-group currency-group"), class_name="rank-groups"),
                           class_name="explorer-charts", key=E.metric),
                    class_name="surface explorer-chart"),
                comparison(),
                el.section(el.div(el.h2(rx.cond(committed, "Open balances", "Expense records")),
                                  el.label("Sort by", el.select(el.option("Latest first"), el.option("Highest amount"),
                                                               value=E.ordering, on_change=E.change_order),
                                           class_name="field"), class_name="section-heading"),
                           el.p(rx.cond(committed, "Select a transaction for its month-end balance. No invoice has been issued.",
                                        "Select a transaction for invoice details. Demo PDF links open a blank tab."),
                                class_name="finding"), records_table(),
                           class_name="surface entry-list"),
                class_name="explorer")),
            el.section(el.h2("No matching expense"), el.p("Open a row from the expense overview."),
                       class_name="surface", role="status")), class_name="workspace"),
        class_name="expense-app",
    )
