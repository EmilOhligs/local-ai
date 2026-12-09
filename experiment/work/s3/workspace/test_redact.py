from redact import redact_emails


def test_single():
    assert redact_emails("Contact anna@example.com today") == "Contact [EMAIL] today"


def test_none():
    assert redact_emails("No address here") == "No address here"
