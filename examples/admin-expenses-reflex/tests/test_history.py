import unittest
from dataclasses import replace
from urllib.parse import parse_qs, urlsplit

from admin_expenses.history import build_trend
from admin_expenses.report import Filters
from admin_expenses.sample import load_sample


class CostTrendTests(unittest.TestCase):
    def setUp(self):
        self.lines = load_sample()
        self.scope = Filters("2026-06")

    def test_all_closed_months_and_fiscal_reset_match_the_spending_trajectory(self):
        trend = build_trend(self.lines, self.scope, cumulative=True)
        self.assertEqual(trend.months, ["Mar 2026", "Apr 2026", "Apr–May 2026", "Apr–Jun 2026"])
        self.assertEqual([c.actual for c in trend.total.cells], ["16.8", "74.4", "155.3", "243.1"])
        self.assertEqual([c.budget for c in trend.total.cells], ["17.0", "80.5", "165.0", "245.5"])
        rows = {row.label: row.cells for row in trend.rows}
        self.assertEqual(len(rows), 5)
        cloud = rows["Cloud services"]
        self.assertEqual([c.actual for c in cloud], ["16.8", "21.7", "46.1", "73.1"])
        self.assertEqual([c.budget for c in cloud], ["17.0", "20.5", "43.0", "63.5"])
        self.assertEqual(rows["Software"][0].actual, "—")
        self.assertFalse(rows["Software"][0].href)
        self.assertNotIn("month", parse_qs(urlsplit(cloud[2].href).query))

    def test_month_bars_use_scoped_spending_not_budget_or_category_maxima(self):
        for scope, amounts in [(self.scope, [16800, 74400, 80900, 87800]),
                               (Filters("2026-05", "Technology", "Platforms"), [16800, 24500, 27200])]:
            trend = build_trend(self.lines, scope, cumulative=False)
            self.assertEqual([c.height for c in trend.total.cells],
                             [f"{100 * n / max(amounts):.3f}%" for n in amounts])

    def test_compare_ranks_changes_by_magnitude_and_links_to_each_month(self):
        trend = build_trend(self.lines, self.scope, cumulative=False, compare_from="2026-05")
        self.assertEqual(trend.months, ["May 2026", "Jun 2026"])
        self.assertEqual(trend.total.change, "+6.9k CHF")
        self.assertEqual([(r.label, r.change) for r in trend.rows], [
            ("Cloud services", "+2.6k CHF"), ("Software", "+2.3k CHF"),
            ("Professional services", "+2.1k CHF"), ("Premises", "−0.6k CHF"),
            ("Staff development", "+0.5k CHF"),
        ])
        self.assertIn("8.5%", trend.summary)
        self.assertIn("Cloud services", trend.summary)
        for month, cell in zip(["2026-05", "2026-06"], trend.rows[0].cells):
            query = parse_qs(urlsplit(cell.href).query)
            self.assertEqual((query["period"], query["month"], query["item"]),
                             ([month], [month], ["Cloud services"]))

    def test_compare_never_imputes_a_missing_category_or_divides_by_zero(self):
        seed = self.lines[1]
        lines = [replace(seed, actual=0), replace(seed, period="2026-06", actual=35),
                 replace(seed, period="2026-06", category="Software", actual=2500)]
        trend = build_trend(lines, self.scope, cumulative=False, compare_from="2026-04")
        self.assertEqual([r.change for r in trend.rows], ["+0.035k CHF", "—"])
        self.assertFalse(trend.rows[1].cells[0].href)
        self.assertNotIn("%", trend.summary)
        self.assertIn("missing", trend.summary.lower())

    def test_monthly_values_follow_scope_and_use_category_even_after_account_grouping(self):
        scope = Filters("2026-05", "Technology", "Platforms", "Original", "Account")
        trend = build_trend(self.lines, scope, cumulative=False)
        self.assertEqual(trend.months[-1], "May 2026")
        self.assertEqual([c.actual for c in trend.total.cells], ["16.8", "24.5", "27.2"])
        rows = {row.label: row.cells for row in trend.rows}
        self.assertEqual(set(rows), {"Cloud services", "Software"})
        may = rows["Cloud services"][-1]
        self.assertEqual((may.actual, may.budget), ("21.6", "18.0"))
        self.assertEqual(parse_qs(urlsplit(may.href).query), {
            "period": ["2026-05"], "month": ["2026-05"], "group": ["Category"],
            "department": ["Technology"], "centre": ["Platforms"], "basis": ["Original"],
            "metric": ["actual"], "item": ["Cloud services"],
        })

    def test_thousands_preserve_small_values_and_distinguish_zero_from_missing(self):
        row = self.lines[1]
        lines = [replace(row, actual=0, original=0), replace(row, period="2026-05", actual=35)]
        trend = build_trend(lines, Filters("2026-05"), cumulative=False)
        self.assertEqual([c.actual for c in trend.rows[0].cells], ["0.0", "0.035"])
        self.assertEqual(build_trend([], Filters(""), cumulative=True).rows, [])

    def test_registering_history_keeps_overview_filters_independent(self):
        from admin_expenses.admin_expenses import history
        from admin_expenses.state import DashboardState

        history()
        overview = DashboardState(_reflex_internal_init=True)
        overview.change_department("Technology")
        self.assertEqual(overview.closing_chart[-1].actual, overview.view.total.actual)
        self.assertEqual(overview.trend.rows, [])
        self.assertEqual(overview.history_url, "")
