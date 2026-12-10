from decimal import Decimal

import pytest

from amount import parse_amount


@pytest.mark.parametrize("text, expected", [
    ("1.234,56", Decimal("1234.56")),
    ("1.234.567,89", Decimal("1234567.89")),
    ("1234,56", Decimal("1234.56")),
    ("12", Decimal("12")),
    ("0,05", Decimal("0.05")),
    ("-5,00 €", Decimal("-5.00")),
    ("  999 €  ", Decimal("999")),
    ("100.000", Decimal("100000")),
])
def test_valid(text, expected):
    assert parse_amount(text) == expected


@pytest.mark.parametrize("text", [
    "", "   ", "abc", "12.50", "1,5", "1,555", "12.34", "1.2345,00",
    "1234.567", "--5", "5-", "5 €€", "5€", "€ 5", ",50", "1.234,",
])
def test_invalid(text):
    with pytest.raises(ValueError):
        parse_amount(text)
