import pytest

from isin import isin_is_valid


@pytest.mark.parametrize("isin", ["US0378331005", "DE0007164600"])
def test_valid(isin):
    assert isin_is_valid(isin) is True


@pytest.mark.parametrize("isin", ["US0378331006", "", "US037833100"])
def test_invalid(isin):
    assert isin_is_valid(isin) is False




@pytest.mark.parametrize("isin", [" US0378331005", "US0378331005 ", "\tDE0007164600", "us0378331005"])
def test_whitespace_and_lower_case_invalid(isin):
    assert isin_is_valid(isin) is False


@pytest.mark.parametrize("isin", ["1S0378331005", "U10378331005", "US037833100A", "\u00c9S0378331005", "US03783310\u00b25"])
def test_structure_and_non_ascii_invalid(isin):
    assert isin_is_valid(isin) is False
