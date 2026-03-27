from __future__ import annotations

from datetime import date, timedelta

COVERAGE_DAYS = 365


def calculate_coverage_end(coverage_start: date) -> date:
    return coverage_start + timedelta(days=COVERAGE_DAYS - 1)


def is_date_within_coverage(*, coverage_start: date, coverage_end: date, target_date: date) -> bool:
    return coverage_start <= target_date <= coverage_end


def birth_date_is_valid(birth_date: date) -> bool:
    return birth_date <= date.today()
