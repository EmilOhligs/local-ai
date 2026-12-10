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




@pytest.mark.parametrize("text, expected", [
    ("1.234.567", Decimal("1234567")),
    ("-1.234,56", Decimal("-1234.56")),
    ("  7,10 €  ", Decimal("7.10")),
    ("1234,00", Decimal("1234.00")),
])
def test_more_valid(text, expected):
    assert parse_amount(text) == expected


@pytest.mark.parametrize("text", ["1,5", "12.34", ".123", "1234.567", "1.234,5", "5,00€", "5,00  €", "--5", "-", " €", "\u00b2", "1,234"])
def test_more_invalid(text):
    with pytest.raises(ValueError):
        parse_amount(text)
