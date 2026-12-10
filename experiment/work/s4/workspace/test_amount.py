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
    ("-5,00 \u20ac", Decimal("-5.00")),
    ("-1.234,56", Decimal("-1234.56")),
    ("1.234.567,00", Decimal("1234567.00")),
    ("1.234", Decimal("1234")),
    ("1234,56", Decimal("1234.56")),
    ("  12,30 \u20ac  ", Decimal("12.30")),
    ("0,05", Decimal("0.05")),
])
def test_valid_more(text, expected):
    assert parse_amount(text) == expected


@pytest.mark.parametrize("text", ["1,5", "12.34", "12.34,00", "1234.567,00", ".123,00", "1.23,00", "1,234", "1e5", "NaN", "+5", "-", "5\u20ac", "5  \u20ac", "1 234,00", "\uff11\uff12", "--5", "5,00 \u20ac \u20ac"])
def test_invalid_more(text):
    with pytest.raises(ValueError):
        parse_amount(text)
