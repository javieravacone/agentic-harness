"""Local fixture adapter. Never connects to a ledger or opens invoice links."""

import csv
from pathlib import Path

from .report import Expense


def load_sample() -> tuple[Expense, ...]:
    with Path(__file__).with_name("sample.csv").open(encoding="utf-8", newline="") as source:
        rows = tuple(Expense(
            r["period"], r["fiscal_year"], r["closed"] == "yes", r["department"], r["cost_centre"],
            r["category"], r["account"], int(r["original"]), int(r["transfers"]), int(r["actual"]),
            int(r["committed"]) if r["committed"] else None,
        ) for r in csv.DictReader(source))
    seen = set()
    for row in rows:
        key = row.period, row.centre, row.account
        if key in seen:
            raise ValueError(f"Duplicate period / cost centre / account in sample.csv: {' / '.join(key)}")
        seen.add(key)
    return rows
