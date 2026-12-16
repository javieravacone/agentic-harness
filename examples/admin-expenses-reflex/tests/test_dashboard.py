import unittest

from admin_expenses.state import DashboardState


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.state = DashboardState(_reflex_internal_init=True)

    def test_starts_with_latest_closed_period_and_explicit_budget_position(self):
        view = self.state.view
        self.assertEqual((view.period_label, view.fiscal_year), ("June 2026", "2026/27"))
        self.assertEqual((view.position_amount, view.position_label), ("2,400", "under budget"))
        self.assertEqual((view.total.budget, view.total.actual, view.total.committed),
                         ("245,500", "243,100", "24,300"))

    def test_documented_june_comparison(self):
        state = self.state
        state.change_period("2026-06")
        state.change_department("Technology")
        state.change_centre("Platforms")
        state.change_basis("Original + transfers")
        for group in ("Category", "Account"):
            state.change_group(group)
            total = state.view.total
            self.assertEqual((total.budget, total.actual, total.committed),
                             ("72,500", "81,800", "10,300"))
        state.toggle_detail("62010 Cloud hosting")
        self.assertEqual([month.actual for month in state.view.months],
                         ["19,300", "21,600", "23,800"])

    def test_filter_regroup_and_drill_down_without_losing_scope(self):
        state = self.state
        state.change_department("Technology")
        state.change_centre("Platforms")
        state.toggle_detail("Cloud services")
        self.assertEqual(state.view.accounts[0].label, "62010 Cloud hosting")
        state.change_period("2026-05")
        self.assertEqual(state.view.months[-1].label, "May 2026")
        self.assertEqual(state.view.total.committed, "12,400")
        state.change_group("Account")
        self.assertEqual((state.department, state.centre, state.period), ("Technology", "Platforms", "2026-05"))
        self.assertFalse(state.view.months)
        self.assertEqual((state.view.total.budget, state.view.total.actual), ("49,000", "51,700"))
        state.change_basis("Original")
        self.assertEqual((state.view.total.budget, state.view.total.actual), ("47,000", "51,700"))

    def test_incompatible_centre_resets_and_empty_scope_does_not_display_zero(self):
        state = self.state
        state.change_centre("Applications")
        state.change_department("Operations")
        self.assertEqual(state.centre, "")
        self.assertNotIn("Applications", state.centres)
        state.change_period("2026-03")
        self.assertFalse(state.view.has_data)
        self.assertEqual(state.view.total.actual, "—")
        state.reset_filters()
        self.assertTrue(state.view.has_data)
