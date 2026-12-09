from decimal import Decimal

import pytest

from amount import parse_amount


@pytest.mark.parametrize("text, expected", [
    ("1.234,56", Decimal("1234.56")),
    ("12", Decimal("12")),
    ("-5,00 €", Decimal("-5.00")),
])
def test_valid(text, expected):
    assert parse_amount(text) == expected


@pytest.mark.parametrize("text", ["", "abc", "12.50"])
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_amount(text)
