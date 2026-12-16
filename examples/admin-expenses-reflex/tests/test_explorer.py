import unittest
from dataclasses import replace
from urllib.parse import parse_qs, urlsplit

from admin_expenses.analysis import budget_board, explore
from admin_expenses.report import BUDGETS, GROUPS, Filters, build_report
from admin_expenses.sample import load_sample


class ExpenseExplorerTests(unittest.TestCase):
    def test_reconciliation_and_centre_comparison_preserve_the_clicked_scope(self):
        lines = load_sample()
        f = Filters("2026-06")
        for metric, value in (("budget", "79,300"), ("ytd", "63,500"), ("variance", "+9,600"),
                              ("remaining", "6,200"), ("available", "−4,300")):
            view = explore(lines, f, "Cloud services", metric)
            self.assertEqual(view.total, value)
            self.assertEqual(view.plan.total.variance_note, "15.1% over budget")
            self.assertEqual({r.total.label: r.total.available for r in view.divisions},
                             {"Technology": "−4,000", "Operations": "−300"})
            centres = {c.label: c for r in view.divisions for c in r.centres}
            self.assertEqual(centres["Workplace"].available, "−350")
            self.assertEqual(centres["Procurement"].available, "50")
            q = parse_qs(urlsplit(centres["Workplace"].links["committed"]).query)
            self.assertEqual([q[k][0] for k in ("item", "department", "centre", "metric")],
                             ["Cloud services", "Operations", "Workplace", "committed"])

    def test_plan_and_invoice_ids_do_not_repeat_across_centres(self):
        lines = load_sample()
        cloud = next(r for r in lines if r.period == "2026-06" and r.account.startswith("62010"))
        extended = (*lines, replace(cloud, centre="Applications", actual=0, original=0, transfers=0, committed=0))
        for group in GROUPS:
            totals = budget_board(extended, Filters("2026-06", group=group)).total
            self.assertEqual((totals.budget, totals.available), ("725,000", "457,600"))
        records = explore(extended, Filters("2026-06"), "Cloud services").records
        self.assertEqual(len(records), len({r.transaction for r in records}))
        self.assertEqual(len(records), len({r.invoice for r in records}))

    def test_absent_close_is_explicit_in_the_series_and_total(self):
        lines = [r for r in load_sample() if not (r.period == "2026-06" and r.account.startswith("62010"))]
        f = Filters("2026-06", group="Account")
        view = explore(lines, f, "62010 Cloud hosting", "committed")
        self.assertEqual((view.total, view.months[-1].label, view.months[-1].value), ("—", "2026-06", "—"))
        report = build_report(lines, f, "62010 Cloud hosting")
        self.assertEqual((report.months[-1].label, report.months[-1].committed), ("2026-06", None))

    def test_invoice_currencies_reconcile_with_the_filtered_chf_total(self):
        lines = load_sample()
        scope = Filters("2026-06", "Technology", "Platforms")
        view = explore(lines, scope, "Cloud services")
        self.assertGreaterEqual(len(view.currencies), 3)
        self.assertEqual(len(view.records), len({r.transaction for r in view.records}))
        self.assertEqual(view.total, "64,700")
        self.assertEqual(sum(int(r.value.replace(",", "")) for r in view.records), 64700)
        for currency in view.currencies:
            invoices = [r for r in view.records if r.currency == currency.label]
            self.assertEqual(currency.value, f"{sum(int(r.value.replace(',', '')) for r in invoices):,}")
            cents = sum(int(r.original.replace(",", "").replace(".", "")) for r in invoices)
            self.assertEqual(currency.original, f"{cents // 100:,}.{cents % 100:02d}")
        ranked = explore(lines, scope, "Cloud services", largest_first=True)
        self.assertEqual(ranked.records, sorted(view.records, key=lambda row: int(row.value.replace(",", "")),
                                                reverse=True))

    def test_annual_plan_is_not_ytd_and_transfers_follow_the_cutoff(self):
        lines = load_sample()
        for group in GROUPS:
            for basis in BUDGETS:
                scope = Filters("2026-06", basis=basis, group=group)
                board = budget_board(lines, scope)
                plan = 721000 if basis == "Original" else 725000
                self.assertEqual(board.total.budget, f"{plan:,}")
                self.assertEqual(board.total.available, f"{plan - 243100 - 24300:,}")
                for metric, link in board.links.items():
                    self.assertEqual(parse_qs(urlsplit(link).query)["metric"], [metric])
                    self.assertEqual(explore(lines, scope, "", metric).total, getattr(board.total, metric))
        april = budget_board(lines, Filters("2026-04"))
        self.assertEqual(april.total.budget, "721,000")

    def test_expense_scope_and_monthly_balances_reconcile(self):
        lines = load_sample()
        scope = Filters("2026-05", "Technology", "Platforms", "Original", "Account")
        for row in build_report(lines, scope).rows:
            for metric in ("actual", "committed"):
                view = explore(lines, scope, row.label, metric)
                expected = getattr(row, metric)
                self.assertEqual(view.total, f"{expected:,}")
                self.assertEqual(sum(int(r.value.replace(",", "")) for r in view.records), expected)
                if metric == "committed":
                    self.assertEqual([r.period for r in view.records], ["2026-05"])
        self.assertIsNone(explore(lines, scope, "62020 Software licences"))

    def test_missing_commitments_do_not_produce_partial_availability(self):
        lines = [replace(r, committed=None) if r.period == "2026-06" and r.category == "Software" else r
                 for r in load_sample()]
        scope = Filters("2026-06")
        self.assertEqual(budget_board(lines, scope).total.available, "—")
        self.assertEqual(explore(lines, scope, "", "committed").total, "—")
        self.assertEqual(explore(lines, scope, "Staff development", "committed").total, "0")
