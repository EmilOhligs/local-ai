from redact import redact_emails


def test_single():
    assert redact_emails("Contact anna@example.com today") == "Contact [EMAIL] today"


def test_none():
    assert redact_emails("No address here") == "No address here"




def test_subdomain():
    assert redact_emails("Mail anna.b@mail.example.co.uk now") == "Mail [EMAIL] now"


def test_final_period_kept():
    assert redact_emails("Write to bob@example.com.") == "Write to [EMAIL]."


def test_multiple_addresses():
    assert redact_emails("a@x.de, b_c+d@sub-1.example.org") == "[EMAIL], [EMAIL]"


def test_empty():
    assert redact_emails("") == ""


def test_pipe_is_not_part_of_tld():
    assert redact_emails("x@example.co|m") == "[EMAIL]|m"


def test_no_single_letter_tld():
    assert redact_emails("x@example.c") == "x@example.c"




def test_local_part_starting_with_punctuation():
    assert redact_emails("-anna@example.com") == "[EMAIL]"
    assert redact_emails("Mail .anna@example.com") == "Mail [EMAIL]"


def test_address_after_non_ascii_letter_is_redacted():
    assert "example.com" not in redact_emails("m\u00fcller@example.com")
