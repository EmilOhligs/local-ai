import pytest

from isin import isin_is_valid


@pytest.mark.parametrize("isin", ["US0378331005", "DE0007164600"])
def test_valid(isin):
    assert isin_is_valid(isin) is True


@pytest.mark.parametrize("isin", ["US0378331006", "", "US037833100"])
def test_invalid(isin):
    assert isin_is_valid(isin) is False




@pytest.mark.parametrize("isin", ["US0378331005", "DE0007164600", "AU0000XVGZA3", "GB0002634946"])
def test_valid_luhn_with_digits_7_8_9_and_letters(isin):
    assert isin_is_valid(isin) is True


@pytest.mark.parametrize("isin", [
    "us0378331005",
    " US0378331005",
    "US0378331005 ",
    "US0378331005\n",
    "120378331005",
    "US037833100A",
    "US03783310-5",
    "US0378331004",
    "AU0000XVGZA4",
    "DE000716460\u0660",
])
def test_invalid_format_or_check_digit(isin):
    assert isin_is_valid(isin) is False
