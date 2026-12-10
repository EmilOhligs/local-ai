import pytest

from isin import isin_is_valid


@pytest.mark.parametrize("isin", ["US0378331005", "DE0007164600"])
def test_valid(isin):
    assert isin_is_valid(isin) is True


@pytest.mark.parametrize("isin", ["US0378331006", "", "US037833100"])
def test_invalid(isin):
    assert isin_is_valid(isin) is False




@pytest.mark.parametrize("isin", ["AU0000XVGZA3", "GB0002634946", "US5949181045"])
def test_valid_with_letters_and_digits_7_to_9(isin):
    assert isin_is_valid(isin) is True


@pytest.mark.parametrize("isin", [
    " US0378331005",
    "US0378331005 ",
    "us0378331005",
    "US03783310²5",
    "US037833100٥",
])
def test_whitespace_lowercase_and_non_ascii_invalid(isin):
    assert isin_is_valid(isin) is False
