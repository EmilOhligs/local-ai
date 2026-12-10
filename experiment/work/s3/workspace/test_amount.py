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
    ("1.234.567,89", Decimal("1234567.89")),
    ("-1.234,56", Decimal("-1234.56")),
    ("  12,50 \u20ac  ", Decimal("12.50")),
    ("12 \u20ac", Decimal("12")),
])
def test_valid_more(text, expected):
    assert parse_amount(text) == expected


@pytest.mark.parametrize("text", [
    "1,5", "12.34", "12.34,00", "1234.567,00", "12,34,56", "12,ab",
    "+5", "--5", "-", "1e5", "NaN", "Infinity", "1_000",
    "5,00\u20ac", "5,00  \u20ac", "\u20ac", "\u0661\u0662",
])
def test_invalid_more(text):
    with pytest.raises(ValueError):
        parse_amount(text)
