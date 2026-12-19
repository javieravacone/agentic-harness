import csv
import unittest

from admin_expenses.analysis import explore, export_records
from admin_expenses.records import RecordQuery
from admin_expenses.report import Filters
from admin_expenses.sample import load_sample


class RecordInvestigationTests(unittest.TestCase):
    def setUp(self):
        self.lines = load_sample()
        self.scope = Filters("2026-06")

    def view(self, metric="actual", **filters):
        return explore(self.lines, self.scope, "Cloud services", metric, query=RecordQuery(**filters))

    def test_marks_and_original_context_follow_the_same_selection(self):
        june = self.view(month="2026-06")
        self.assertEqual((june.total, june.context_total, june.count), ("27,000", "73,100", 9))
        self.assertEqual([m.value for m in june.months], ["21,700", "24,400", "27,000"])
        usd = self.view(currency="USD", party="Nimbus Works")
        self.assertEqual((usd.total, usd.count), ("35,585", 3))
        self.assertEqual([r.label for r in usd.currencies], ["USD"])
        self.assertEqual(sum(int(m.value.replace(",", "")) for m in usd.months), 35585)
        self.assertEqual([(d.total.label, d.total.selected) for d in usd.divisions], [("Technology", "35,585")])
        self.assertEqual(usd.divisions[0].centres[0].portion, "100.0%")
        self.assertEqual(self.view("committed", month="2026-05").total, "11,500")
        cumulative = self.view(trend="cumulative")
        self.assertEqual([m.value for m in cumulative.months], ["21,700", "46,100", "73,100"])
        self.assertEqual(cumulative.months[-1].budget, "63,500")

    def test_search_fields_and_chf_limits_are_applied_before_totals(self):
        invoice = self.view().records[0]
        for text in (invoice.invoice.lower(), invoice.ledger, invoice.transaction, invoice.party, invoice.description):
            result = self.view(search=text, minimum="13090", maximum="13090")
            self.assertEqual((result.total, result.records), ("13,090", [invoice]))
        empty = self.view(search="missing invoice")
        self.assertEqual((empty.count, empty.total, empty.records), (0, "0", []))
        self.assertTrue(self.view(minimum="500", maximum="1").error)
        self.assertTrue(self.view(minimum="nan").error)

    def test_header_sort_pagination_and_export_keep_the_entire_filtered_set(self):
        first = self.view(order="value")
        last = self.view(order="value", page=first.pages)
        self.assertGreater(first.count, len(first.records))
        self.assertEqual(first.total, last.total)
        self.assertEqual(last.records[-1].value, "13,090")
        self.assertEqual(self.view(order="-party").records[0].party, "Signal Grove")
        query = RecordQuery(order="value", minimum="300", page=2)
        data = export_records(self.lines, self.scope, "Cloud services", "actual", query)
        records = list(csv.DictReader(data.splitlines()))
        expected = self.view(order="value", minimum="300")
        self.assertEqual(len(records), expected.count)
        self.assertEqual(sum(int(r["Total amount (CHF)"]) for r in records), int(expected.total.replace(",", "")))
        self.assertEqual(records[0]["Transaction"], expected.records[0].transaction)
        self.assertEqual(len({r["Invoice"] for r in records}), expected.count)
