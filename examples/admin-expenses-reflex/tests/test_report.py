import unittest
from dataclasses import replace

from admin_expenses.report import Expense, Filters, build_report, closed_periods


def line(period, year, department, centre, category, budget, transfers, actual, committed, closed=True):
    return Expense(period, year, closed, department, centre, category, category + " account",
                   budget, transfers, actual, committed)


class ReportTests(unittest.TestCase):
    def setUp(self):
        software = ("Technology", "Platform", "Software")
        premises = ("Operations", "Workplace", "Premises")
        self.lines = [
            line("2026-03", "2025/26", *software, 900, 0, 800, 700),
            line("2026-04", "2026/27", *software, 100, 10, 110, 80),
            line("2026-04", "2026/27", *premises, 60, 0, 50, 30),
            line("2026-05", "2026/27", *software, 90, -5, 100, 25),
            line("2026-05", "2026/27", *premises, 60, 15, 55, 10),
            line("2026-06", "2026/27", *software, 900, 0, 800, 700, closed=False),
        ]
        self.filters = Filters("2026-05")

    def test_ytd_flows_and_only_the_selected_month_end_commitments(self):
        self.assertEqual(closed_periods(self.lines)[-1], "2026-05")
        report = build_report(self.lines, self.filters)
        self.assertEqual(report.fiscal_year, "2026/27")
        self.assertEqual((report.total.budget, report.total.actual, report.total.committed), (330, 315, 35))
        self.assertEqual([(r.label, r.variance) for r in report.rows], [("Software", 15), ("Premises", -30)])
        earlier = build_report(self.lines, replace(self.filters, period="2026-04"))
        self.assertEqual((earlier.total.budget, earlier.total.actual, earlier.total.committed), (170, 160, 110))

    def test_changing_budget_basis_changes_only_budget(self):
        original = build_report(self.lines, replace(self.filters, basis="Original")).total
        self.assertEqual((original.budget, original.actual, original.committed), (310, 315, 35))

    def test_changing_group_keeps_the_same_filtered_figures(self):
        for group, label in (("Category", "Software"), ("Cost centre", "Platform"), ("Account", "Software account")):
            with self.subTest(group=group):
                scope = replace(self.filters, department="Technology", centre="Platform", group=group)
                view = build_report(self.lines, scope)
                self.assertEqual([(r.label, r.budget, r.actual, r.committed) for r in view.rows],
                                 [(label, 195, 210, 25)])
                self.assertEqual(view.total.variance, 15)

    def test_detail_explains_the_selected_row_without_changing_the_overview(self):
        report = build_report(self.lines, self.filters, selected="Software")
        self.assertEqual(report.total.actual, 315)
        self.assertEqual([(r.label, r.budget, r.actual, r.committed) for r in report.months],
                         [("2026-04", 110, 110, 80), ("2026-05", 85, 100, 25)])
        self.assertEqual([(r.label, r.actual) for r in report.accounts], [("Software account", 210)])

    def test_no_records_unknown_snapshot_and_a_reported_zero_are_different(self):
        empty = build_report(self.lines, replace(self.filters, centre="No match"))
        self.assertIsNone(empty.total)
        self.assertFalse(empty.rows)
        missing = [r for r in self.lines if not (r.period == "2026-05" and r.centre == "Platform")]
        shared = [replace(r, category="Shared") for r in missing]
        incomplete = build_report(shared, self.filters, selected="Shared")
        self.assertIsNone(incomplete.total.committed)
        self.assertIsNone(incomplete.months[-1].committed)
        zero = [replace(r, committed=0) for r in self.lines]
        self.assertEqual(build_report(zero, self.filters).total.committed, 0)
