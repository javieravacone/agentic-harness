import unittest
from admin_expenses.state import DashboardState


class ClosingChartTests(unittest.TestCase):
    def test_chart_follows_the_scope_and_ends_at_visible_totals(self):
        state = DashboardState(_reflex_internal_init=True)
        state.change_department("Technology")
        state.change_period("2026-05")
        points = state.closing_chart
        self.assertEqual([r.label for r in points], ["Apr", "May"])
        self.assertEqual((points[-1].actual, points[-1].budget),
                         (state.view.total.actual, state.view.total.budget))
        state.change_basis("Original")
        self.assertEqual(state.closing_chart[-1].budget, state.view.total.budget)
