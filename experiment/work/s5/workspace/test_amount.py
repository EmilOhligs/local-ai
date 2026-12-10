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
    ("-5,00", Decimal("-5.00")),
    ("-1.234,56 \u20ac", Decimal("-1234.56")),
    ("1.234.567,89", Decimal("1234567.89")),
    ("1.234.567", Decimal("1234567")),
    ("1.234", Decimal("1234")),
    ("  12,50  ", Decimal("12.50")),
    ("0,05", Decimal("0.05")),
])
def test_more_valid(text, expected):
    assert parse_amount(text) == expected


@pytest.mark.parametrize("text", [
    "1,5", "1,555", "12.34", "12.34,56", "1234.567", ".123", "1.23.456",
    "NaN", "Infinity", "1e3", "+5", "--5", "-", ",50", "5,", "5\u20ac", "5  \u20ac",
    "1 234,56", "\u0661\u0662",
])
def test_more_invalid(text):
    with pytest.raises(ValueError):
        parse_amount(text)
