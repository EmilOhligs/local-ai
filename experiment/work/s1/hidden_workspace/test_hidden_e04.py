from decimal import Decimal

import pytest

from cents import round_cents


@pytest.mark.parametrize("value, expected", [
    ("0.125", "0.12"),
    ("0.135", "0.14"),
    ("0.1251", "0.13"),
    ("-0.125", "-0.12"),
    ("-0.135", "-0.14"),
    ("5", "5.00"),
    ("2.5", "2.50"),
    ("1234567.005", "1234567.00"),
])
def test_rounding(value, expected):
    result = round_cents(Decimal(value))
    assert result == Decimal(expected)
    assert str(result) == expected


@pytest.mark.parametrize("value", [0.125, 5, "0.125", None])
def test_type_error(value):
    with pytest.raises(TypeError):
        round_cents(value)
