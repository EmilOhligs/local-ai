import pytest

from iban import iban_is_valid


@pytest.mark.parametrize("iban", ["DE89370400440532013000", "GB82WEST12345698765432"])
def test_valid(iban):
    assert iban_is_valid(iban) is True


@pytest.mark.parametrize("iban", ["DE89370400440532013001", "", "DE89"])
def test_invalid(iban):
    assert iban_is_valid(iban) is False




@pytest.mark.parametrize("iban", ["DE89\uff13" + "70400440532013000", "DE\u00b29370400440532013000", "DE89370400440532013\u0660\u0660\u0660"])
def test_non_ascii_is_invalid_and_does_not_raise(iban):
    assert iban_is_valid(iban) is False


def test_spaces_and_lowercase():
    assert iban_is_valid("de89 3704 0044 0532 0130 00") is True




@pytest.mark.parametrize("iban", ["GB82WE\u017fT12345698765432", "gb82we\u017ft12345698765432", "GB82WE\ufb0612345698765432"])
def test_non_ascii_that_uppercases_to_ascii_is_invalid(iban):
    assert iban_is_valid(iban) is False
