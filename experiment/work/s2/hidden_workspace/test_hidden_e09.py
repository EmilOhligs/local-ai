import pytest

from redact import redact_emails


@pytest.mark.parametrize("text, expected", [
    ("Contact anna@example.com today", "Contact [EMAIL] today"),
    ("Write to anna@example.com.", "Write to [EMAIL]."),
    ("a@b.de, c.d+tag@mail.example.org", "[EMAIL], [EMAIL]"),
    ("(first_last%1@sub-domain.example.co.uk)", "([EMAIL])"),
    ("No address here", "No address here"),
    ("", ""),
    ("user@localhost stays", "user@localhost stays"),
    ("price 5 @ 3.50", "price 5 @ 3.50"),
    ("x@y.c is too short", "x@y.c is too short"),
])
def test_redact(text, expected):
    assert redact_emails(text) == expected
