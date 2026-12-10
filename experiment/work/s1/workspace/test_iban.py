import pytest

from iban import iban_is_valid


@pytest.mark.parametrize("iban", ["DE89370400440532013000", "GB82WEST12345698765432"])
def test_valid(iban):
    assert iban_is_valid(iban) is True


@pytest.mark.parametrize("iban", ["DE89370400440532013001", "", "DE89"])
def test_invalid(iban):
    assert iban_is_valid(iban) is False




def test_lowercase_and_spaces_accepted():
    assert iban_is_valid("de89 3704 0044 0532 0130 00") is True


@pytest.mark.parametrize("iban", [
    "DE8937040044053201300٠",  # Arabic-Indic zero instead of ASCII 0
    "DE8937040044053201300²",  # superscript two
    "DÄ89370400440532013000",  # non-ASCII letter in the country code
])
def test_non_ascii_is_invalid_and_never_raises(iban):
    assert iban_is_valid(iban) is False




@pytest.mark.parametrize("iban", [
    "GB82WE\u017fT12345698765432",  # long s, upper() gives 'S'
    "GB17WE\u0131S12345698765432",  # dotless i, upper() gives 'I'
])
def test_non_ascii_letters_that_uppercase_to_ascii_are_invalid(iban):
    assert iban_is_valid(iban) is False
