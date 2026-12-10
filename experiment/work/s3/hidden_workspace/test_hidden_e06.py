from datetime import date

import pytest

from day_count import days_30e_360


@pytest.mark.parametrize("start, end, expected", [
    (date(2026, 1, 15), date(2027, 1, 15), 360),
    (date(2026, 1, 31), date(2026, 2, 28), 28),
    (date(2026, 1, 30), date(2026, 3, 31), 60),
    (date(2026, 1, 31), date(2026, 3, 31), 60),
    (date(2026, 2, 28), date(2026, 3, 31), 32),
    (date(2024, 2, 29), date(2024, 3, 1), 2),
    (date(2026, 5, 10), date(2026, 5, 10), 0),
    (date(2025, 12, 31), date(2026, 1, 1), 1),
])
def test_days(start, end, expected):
    assert days_30e_360(start, end) == expected


def test_end_before_start():
    with pytest.raises(ValueError):
        days_30e_360(date(2026, 2, 1), date(2026, 1, 31))
