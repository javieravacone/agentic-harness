import subprocess
import sys
import unittest
from io import StringIO
from pathlib import Path
from unittest.mock import patch

from admin_expenses import sample


class InputContractTests(unittest.TestCase):
    def test_empty_and_open_only_datasets_render_and_reset(self):
        for size in (0, 1):
            with self.subTest(size=size):
                code = """
import sys
from dataclasses import replace
from admin_expenses import sample
row = replace(sample.load_sample()[0], closed=False)
sample.load_sample = lambda: (row,) * int(sys.argv[1])
from admin_expenses.state import DashboardState
s = DashboardState(_reflex_internal_init=True)
assert not s.view.has_data
s.reset_filters()
assert not s.view.has_data
"""
                p = subprocess.run([sys.executable, "-B", "-c", code, str(size)],
                                   cwd=Path(sample.__file__).resolve().parents[1], capture_output=True, text=True)
                self.assertEqual(p.returncode, 0, p.stderr)

    def test_duplicate_month_centre_account_is_rejected_in_both_orders(self):
        header = "period,fiscal_year,closed,department,cost_centre,category,account,original,transfers,actual,committed\n"
        key = "2026-05,2026/27,yes,Operations,Hub,Facilities,Lease,"
        for amounts in [("100,0,90,11", "20,0,18,19"), ("20,0,18,19", "100,0,90,11")]:
            csv = header + "".join(key + amount + "\n" for amount in amounts)
            with patch.object(Path, "open", return_value=StringIO(csv)), self.assertRaisesRegex(ValueError, "Duplicate"):
                sample.load_sample()
