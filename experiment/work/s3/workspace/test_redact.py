from redact import redact_emails


def test_single():
    assert redact_emails("Contact anna@example.com today") == "Contact [EMAIL] today"


def test_none():
    assert redact_emails("No address here") == "No address here"




import pytest


@pytest.mark.parametrize("text, expected", [
    ("", ""),
    ("Mail anna@example.com.", "Mail [EMAIL]."),
    ("a.b_c%d+e-f@mail.sub-domain.example.org", "[EMAIL]"),
    ("+anna@example.com", "[EMAIL]"),
    ("anna@example.com, bob@test.de", "[EMAIL], [EMAIL]"),
    ("anna@example..com", "anna@example..com"),
    ("anna@example.c|om", "anna@example.c|om"),
    ("anna@example.c", "anna@example.c"),
])
def test_definition(text, expected):
    assert redact_emails(text) == expected
