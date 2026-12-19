import reflex as rx

from .analysis import FX, MEASURES, METRICS, Allocation, CurrencyMark, Division, Entry, MonthMark, RankMark
from .records import HEADERS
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
    def target(key, left, width):
        return new_window(row.links[key], el.span(MEASURES[key], class_name="sr-only"),
                          title=MEASURES[key] + " · CHF " + getattr(row, key), tab_index=-1,
                          style={"left": left, "width": width}, class_name="track-link")

    return el.div(
        el.i(class_name="reserved", style={"transform": "scaleX(" + row.used_width + ")"}),
        el.i(class_name="used", style={"transform": "scaleX(" + row.actual_width + ")"}),
        rx.cond(row.budget != "—", el.i(class_name="plan-mark",
                                       style={"transform": "translateX(" + row.budget_mark + ")"})),
        rx.cond(row.budget != "—", target("budget", "0%", "100%")),
        target("committed", "0%", row.used_width),
        target("actual", "0%", row.actual_width),
        rx.cond(row.budget != "—", target("budget", "calc(" + row.budget_mark + " - 4px)", "8px")),
        class_name="allocation-track",
    )


def allocation(row: rx.Var[Allocation]):
    return el.div(
        new_window(row.links["actual"], el.strong(row.label),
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
        new_window(S.board.links[key], el.span(label),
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
        el.p("Negative availability means the plan is exceeded.", class_name="finding"),
        class_name="budget-board surface",
    )


def mark_button(mark, field, *children, css="ranking"):
    account = field == "account"
    selected = (E.selection.account if account else getattr(E.query, field)) == mark.label
    handler = E.narrow if account else E.filter_records
    return el.button(*children, class_name=css, type="button", custom_attrs={"aria-pressed": selected},
                     on_click=handler(field, rx.cond(selected, "", mark.label)))


def rankings(title, rows, field):
    def rank(mark: rx.Var[RankMark]):
        return mark_button(mark, field, el.div(el.span(mark.label), el.b(mark.value)),
                           el.div(el.i(class_name="rank-fill", style={"transform": "scaleX(" + mark.size + ")"}),
                                  class_name="rank-track"),
                           el.small(mark.percentage, " of selection", class_name="rank-note"))

    return el.section(el.h3(title), rx.cond(E.detail.total == "—", el.p("Incomplete snapshot"),
                                           rx.foreach(rows, rank)), class_name="rank-group")


def currency_rank(mark: rx.Var[CurrencyMark]):
    return mark_button(mark, "currency",
        el.div(el.b(mark.label), el.span(mark.percentage), el.b("CHF ", mark.value)),
        el.div(el.i(class_name="rank-fill", style={"transform": "scaleX(" + mark.size + ")"}),
               class_name="rank-track"),
        el.small(mark.label, " ", mark.original, " original"), css="ranking currency-rank",
    )


def month(mark: rx.Var[MonthMark]):
    return mark_button(mark, "month",
                       rx.cond(mark.value != "—", el.i(style={"bottom": mark.size})),
                       el.div(el.span(mark.label), el.b(mark.value),
                              rx.cond(mark.budget != "—", el.small("Plan ", mark.budget)),
                              el.small(mark.note, class_name="rank-note")), css="month-point")


def trends():
    cumulative = E.query.trend == "cumulative"
    return el.div(
        el.div(el.h3("Cost by month · CHF"),
               rx.cond(E.metric == "actual",
                       el.div(*[el.button(name, type="button", on_click=E.filter_records("trend", key),
                                          custom_attrs={"aria-pressed": E.query.trend == key})
                                for name, key in (("Monthly", "monthly"), ("Cumulative", "cumulative"))],
                              class_name="view-switch")), class_name="trend-heading"),
        el.div(el.div(el.svg(el.path(d=E.detail.budget_path, fill="none", stroke="currentColor",
                                    stroke_width="2", stroke_dasharray="5 4", vector_effect="non-scaling-stroke",
                                    class_name="trend-plan"),
                            el.path(d=E.detail.path, fill="none", stroke="currentColor",
                                    stroke_width="3", vector_effect="non-scaling-stroke"),
                            view_box="0 0 300 100", preserve_aspect_ratio="none",
                            custom_attrs={"aria-hidden": "true"}),
                      rx.foreach(E.detail.months, month), class_name="trend-plot"), class_name="trend-scroll"),
        el.p(rx.cond(E.metric == "committed", "Select a month to see its closing balance.",
                     rx.cond(cumulative, "Cumulative line. Select a month to isolate that month’s invoices.",
                             rx.cond(E.detail.budget_path != "", "Solid: actual. Dashed: budget.",
                                     "No budget is assigned to this selection.")))), class_name="trend")


def copy_reference(value):
    return el.button("Copy", type="button", class_name="copy-reference",
                     custom_attrs={"data-copy": value, "aria-label": "Copy " + value})


def invoice_group(title, *fields):
    return el.div(el.h3(title), el.dl(*[el.div(el.dt(label), el.dd(value)) for label, value in fields]))


def entry(row: rx.Var[Entry]):
    opened = E.expanded == row.transaction
    panel_id = "record-" + row.transaction
    invoice = rx.cond(row.invoice != "",
                      new_window("about:blank", "Demo ↗", class_name="invoice-link",
                                 title="Demo link only · No PDF available",
                                 custom_attrs={"aria-label": row.invoice + " · Demo link opens a blank tab"}),
                      el.span("—", title="No invoice for open commitments"))
    return rx.fragment(
        el.tr(
            el.td(row.ledger),
            el.th(el.button(el.span(class_name="disclosure", custom_attrs={"aria-hidden": "true"}),
                            el.span(el.span(row.party, class_name="mobile-party"),
                                    el.span(row.period, class_name="mobile-period"),
                                    el.span(row.transaction, class_name="transaction-id")),
                            type="button", class_name="group-button",
                            custom_attrs={"aria-expanded": opened, "aria-controls": rx.cond(opened, panel_id, None)},
                            on_click=E.toggle_record(row.transaction)), scope="row"),
            el.td(row.period), el.td(row.party), el.td(row.description), el.td(invoice),
            el.td(row.currency, " ", row.original), el.td(el.b(row.value)),
            class_name=rx.cond(opened, "record-line is-open", "record-line"),
        ),
        rx.cond(opened, el.tr(el.td(
            el.div(invoice_group("References",
                      ("Transaction", el.span(row.transaction, copy_reference(row.transaction))),
                      ("Invoice", rx.cond(row.invoice != "", el.span(row.invoice, copy_reference(row.invoice)),
                                          "Not invoiced")),
                      ("Party name", row.party), ("Description", row.description)),
                   invoice_group("Allocation", ("General ledger", row.ledger), ("Account", row.account),
                                 ("Department", row.department), ("Cost centre", row.centre)),
                   invoice_group("Amounts", ("Period", row.period), ("Original amount", row.currency + " " + row.original),
                                 ("Sample exchange rate", "1 " + row.currency + " = " + row.rate + " CHF"),
                                 ("Total amount", "CHF " + row.value)),
                   el.span(role="status", class_name="copy-status"), id=panel_id, class_name="invoice-detail"),
            col_span=8, class_name="record-panel"))),
    )


def records_table():
    def column(key, label):
        order = E.query.order
        direction = rx.cond(order == key, "ascending", rx.cond(order == "-" + key, "descending", "none"))
        return el.th(el.button(label, type="button",
                               on_click=E.change_order(rx.cond(order == key, "-" + key, key))),
                     scope="col", custom_attrs={"aria-sort": direction})

    return el.div(el.table(
        el.thead(el.tr(*[column(key, label) for key, label in HEADERS.items()])),
        el.tbody(rx.foreach(E.detail.records, entry)),
        el.tfoot(el.tr(el.th("Total amount", col_span=7, scope="row"), el.td(E.detail.total))),
        class_name="records-table"),
        class_name="table-scroll", tab_index=0, role="region", custom_attrs={"aria-label": "Expense records"})


def record_controls():
    def text_input(label, field, kind="number"):
        return el.label(el.span(label),
                        el.input(type=kind, value=getattr(E.query, field),
                                 on_change=lambda value: E.filter_records(field, value),
                                 placeholder="Invoice, party, GL, text…" if kind == "search" else "Any"),
                        class_name="field")

    def select(label, field, *choices):
        return el.label(el.span(label), el.select(el.option("All", value=""), *choices,
                        value=getattr(E.query, field), on_change=lambda value: E.filter_records(field, value)),
                        class_name="field")

    return el.div(text_input("Find records", "search", "search"),
                  select("Period", "month", rx.foreach(E.detail.months, lambda m: el.option(m.label, value=m.label))),
                  select("Currency", "currency", *[el.option(c, value=c) for c in FX]),
                  text_input("Min CHF", "minimum"), text_input("Max CHF", "maximum"),
                  rx.cond(E.detail.filtered, el.button("Clear selection", type="button", on_click=E.clear_records,
                                                       class_name="quiet-button")),
                  class_name="record-controls")


def record_list():
    detail = E.detail
    committed = E.metric == "committed"
    options = {"-period": "Latest first", "-value": "Highest amount"}
    for key, label in HEADERS.items():
        options[key] = label + " ↑"
        options.setdefault("-" + key, label + " ↓")
    return el.section(
        el.div(el.h2(rx.cond(committed, "Open balances", "Expense records")),
               el.label("Sort by", el.select(*[el.option(label, value=key) for key, label in options.items()],
                                             value=E.query.order, on_change=E.change_order), class_name="field"),
               el.button("Export CSV", type="button", on_click=E.download, class_name="export",
                         disabled=(detail.count == 0) | (detail.total == "—")), class_name="section-heading"),
        record_controls(),
        el.div(el.p(rx.cond(committed, "Month-end balances · no invoices.", "Demo PDF links open a blank tab.")),
               el.strong(detail.count, " records · CHF ", detail.total, role="status"), class_name="record-summary"),
        rx.cond(detail.error != "", el.p(detail.error, role="alert"),
                rx.cond(detail.count == 0,
                        el.div(el.h3("No matching records"), el.p("Change the filters or clear the selection."),
                               class_name="no-records"), records_table())),
        el.div(el.button("Previous page", type="button", disabled=detail.page <= 1,
                         on_click=E.change_page(detail.page - 1)),
               el.span("Page ", detail.page, " of ", detail.pages),
               el.button("Next page", type="button", disabled=detail.page >= detail.pages,
                         on_click=E.change_page(detail.page + 1)), class_name="record-pages"),
        class_name="surface entry-list", id="records", tab_index=-1)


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
    def value(label, content, style=""):
        return el.div(el.small(label), content, class_name=style)

    bar = el.i(style={"width": row.actual_width})
    return el.div(heading,
                  rx.cond(E.detail.filtered,
                          rx.fragment(value("Selected CHF", new_window(row.selection_link, row.selected)),
                                      value("Share", el.span(bar, row.portion), "unit-actual")),
                          rx.fragment(value("Annual plan", amount_link(row, "budget")),
                                      value("Actual", el.span(bar, amount_link(row, "actual")), "unit-actual"),
                                      value("Committed", amount_link(row, "committed")),
                                      value("Available", el.b(amount_link(row, "available"),
                                                            class_name=rx.cond(row.shortfall, "over", ""))))),
                  class_name=rx.cond(E.detail.filtered, "unit-grid filtered " + css, "unit-grid " + css))


def centre_row(row: rx.Var[Allocation]):
    return unit_row(row, el.span(row.label), "centre-row")


def division(group: rx.Var[Division]):
    opened = E.unit == group.total.label
    heading = el.button(el.span(class_name="disclosure", custom_attrs={"aria-hidden": "true"}),
                        group.total.label, type="button", on_click=E.toggle_unit(group.total.label),
                        class_name="group-button", custom_attrs={"aria-expanded": opened})
    return el.div(unit_row(group.total, heading, "department-row"), rx.cond(opened, rx.foreach(group.centres, centre_row)))


def comparison():
    return el.section(
        el.h2("Departments and cost centres"),
        el.p(rx.cond(E.detail.filtered, "Matching records · CHF.", "Fiscal year through the selected close · CHF."),
             " Expand a department to compare centres."),
        el.div(rx.cond(E.detail.filtered,
                        el.div(el.span("Department"), el.span("Selected CHF"), el.span("Share of selection"),
                               class_name="unit-grid filtered unit-head"),
                        el.div(*[el.span(name) for name in ("Department", "Annual plan", "Actual", "Committed", "Available")],
                               class_name="unit-grid unit-head")), rx.foreach(E.detail.divisions, division),
               class_name="table-scroll", role="region", tab_index=0,
               custom_attrs={"aria-label": "Compare departments and cost centres"}),
        class_name="surface unit-comparison", id="comparison", tab_index=-1,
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
                                total.explanation)),
                   el.div(stack(total), el.div(el.span(el.i(class_name="used"), "Actual"),
                          el.span(el.i(class_name="reserved"), "Committed"), el.span("│ Annual plan"),
                          class_name="plan-values"), class_name="plan-summary")),
            el.dl(*[line(k) for k in ("budget", "actual", "remaining", "committed", "available", "ytd", "variance")]),
            class_name="reconciliation"), class_name="surface", id="charts", tab_index=-1),
        comparison(),
        el.section(el.h2("Allocation details · CHF"),
                   el.div(el.table(el.thead(el.tr(*[el.th(h, scope="col") for h in
                                                    ("Expense", "Annual plan", "Budget YTD", "Actual", "Variance",
                                                     "Committed", "Available")])),
                                   el.tbody(rx.foreach(board.rows, plan_row))),
                          class_name="table-scroll", tab_index=0, role="region",
                          custom_attrs={"aria-label": "Annual allocations in CHF"}),
                   class_name="surface entry-list", id="records", tab_index=-1),
        class_name="explorer",
    )


def detail_filters():
    def selector(label, key, current, choices):
        return el.label(el.span(label),
                        el.select(el.option("All", value=""),
                                  rx.foreach(choices, lambda value: el.option(value, value=value)),
                                  value=current, on_change=lambda value: E.narrow(key, value)),
                        class_name="field")

    s = E.selection
    return el.section(
        selector("Department", "department", s.department, s.departments),
        selector("Cost centre", "centre", s.centre, s.centres),
        selector("Category", "category", s.category, s.categories),
        selector("Account", "account", s.account, s.accounts),
        el.button("Clear filters", type="button", on_click=E.clear_scope, class_name="quiet-button"),
        active_filters(),
        class_name="detail-filters", custom_attrs={"aria-label": "Expense filters"},
    )


def active_filters():
    def chip(label, key, value, handler):
        return rx.cond(value != "",
                       el.button(label, value, " ×", type="button", on_click=handler(key, ""),
                                 custom_attrs={"aria-label": "Remove " + label + value}))

    return el.div(*[chip("", key, getattr(E.selection, key), E.narrow)
                    for key in ("department", "centre", "category", "account")],
                  *[chip(label, key, getattr(E.query, key), E.filter_records)
                    for label, key in (("", "month"), ("", "party"), ("", "currency"),
                                       ("Search: ", "search"), ("Min CHF ", "minimum"), ("Max CHF ", "maximum"))],
                  class_name="active-filters", custom_attrs={"aria-label": "Active filters"})


def explorer():
    detail = E.detail
    committed = E.metric == "committed"
    plan = (E.metric != "actual") & ~committed
    return el.div(
        el.header(el.div(el.a("← Expense overview", href=E.overview_url),
                         el.nav(el.a(rx.cond(plan, "Summary", "Charts"), href="#charts"),
                                el.a("Compare", href="#comparison"),
                                el.a(rx.cond(plan, "Allocations", "Records"), href="#records"),
                                # Keep the bound nav mounted, but only expose links with destinations.
                                visibility=rx.cond(detail, "visible", "hidden"),
                                custom_attrs={"aria-label": "Expense sections"}),
                         el.span("Synthetic data", class_name="sample-label"),
                         class_name="topline-inner"), class_name="topline"),
        el.main(rx.cond(detail, rx.cond(detail.plan, plan_detail(),
            el.div(
                el.div(el.div(el.h1(detail.label), el.p(detail.scope)),
                       switch("Actual cost", "Committed cost", committed, E.select_cost), class_name="page-heading"),
                detail_filters(),
                el.section(
                    el.div(el.div(el.p(E.cost_label),
                                  el.h2("CHF ", detail.total, class_name="explorer-total"),
                                  rx.cond(detail.filtered, el.p(E.context_label, detail.context_total)),
                                  custom_attrs={"aria-live": "polite"}),
                           el.p(rx.cond(detail.error != "", detail.error,
                                        rx.cond(detail.total == "—", "Incomplete snapshot",
                                                "Select a value to filter. Select it again to undo."))),
                           class_name="section-heading"),
                    el.div(trends(),
                           el.div(rankings("By account", detail.accounts, "account"),
                                  rankings("By party", detail.parties, "party"),
                                  el.section(el.h3("By currency"),
                                             rx.cond(detail.total == "—", el.p("Incomplete snapshot"),
                                                     rx.foreach(detail.currencies, currency_rank)),
                                             class_name="rank-group currency-group"), class_name="rank-groups"),
                           class_name="explorer-charts", key=E.metric),
                    class_name="surface explorer-chart", id="charts", tab_index=-1),
                comparison(), record_list(),
                class_name="explorer")),
            el.section(el.h2("No matching expense"), el.p("Open a row from the expense overview."),
                       class_name="surface", role="status")), class_name="workspace"),
        el.button(type="button", hidden=True, on_click=E.restore, custom_attrs={"data-restore-query": "true"}),
        rx.script(src="/report-nav.js"), class_name="expense-app", custom_attrs={"data-permalink": E.permalink},
    )
