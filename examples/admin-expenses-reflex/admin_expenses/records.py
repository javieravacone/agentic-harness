"""Filters, ordering and export shared by the two cost views."""

import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from io import StringIO


PAGE_SIZE = 12
HEADERS = {
    "ledger": "General ledger", "transaction": "Transaction", "period": "Period",
    "party": "Party name", "description": "Description", "invoice": "Invoice",
    "original": "Original amount", "value": "Total amount (CHF)",
}


@dataclass(frozen=True)
class RecordQuery:
    month: str = ""
    party: str = ""
    currency: str = ""
    search: str = ""
    minimum: str = ""
    maximum: str = ""
    trend: str = "monthly"
    order: str = "-period"
    page: int = 1

    @property
    def filtered(self):
        return any((self.party, self.currency, self.search, self.minimum, self.maximum))

    def bounds(self):
        try:
            lo, hi = (Decimal(s) if s else None for s in (self.minimum, self.maximum))
            if any(n is not None and not n.is_finite() for n in (lo, hi)):
                raise InvalidOperation
        except InvalidOperation:
            return None, None, "Enter a valid amount in CHF."
        if lo is not None and hi is not None and lo > hi:
            return lo, hi, "Minimum exceeds maximum."
        return lo, hi, ""


def select_records(rows, committed, query, generate):
    """Keep numeric CHF and original cents numeric until rendering or CSV export."""
    lo, hi, error = query.bounds()
    if error:
        return
    term = query.search.strip().casefold()
    for row in rows:
        for value, cents, entry in generate(row, committed):
            if query.party and entry.party != query.party:
                continue
            if query.currency and entry.currency != query.currency:
                continue
            if term and not any(term in field.casefold() for field in (
                entry.invoice, entry.ledger, entry.transaction, entry.party, entry.description, entry.account
            )):
                continue
            if lo is not None and (value is None or value < lo):
                continue
            if hi is not None and (value is None or value > hi):
                continue
            yield value, cents, entry


def sort_records(entries, order):
    field = order.removeprefix("-")
    if field not in HEADERS:
        field = "period"

    def key(item):
        value, cents, entry = item
        if field == "original":
            # Never compare different source currencies as though they had the same unit.
            return entry.currency, cents or 0
        if field == "value":
            return value or 0, entry.period
        return getattr(entry, field), value or 0

    entries.sort(key=key, reverse=order.startswith("-"))


def records_csv(entries):
    buffer = StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow([*HEADERS.values(), "Currency", "CHF per unit", "Department", "Cost centre", "Account"])
    for value, _, entry in entries:
        writer.writerow([entry.ledger, entry.transaction, entry.period, entry.party, entry.description, entry.invoice,
                         entry.original.replace(",", "").replace("−", "-"), value, entry.currency, entry.rate,
                         entry.department, entry.centre, entry.account])
    return buffer.getvalue()
