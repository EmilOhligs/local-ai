from datetime import date

import pytest

from day_count import days_30e_360


def test_full_year():
    assert days_30e_360(date(2026, 1, 15), date(2027, 1, 15)) == 360


def test_end_before_start():
    with pytest.raises(ValueError):
        days_30e_360(date(2026, 2, 1), date(2026, 1, 1))
