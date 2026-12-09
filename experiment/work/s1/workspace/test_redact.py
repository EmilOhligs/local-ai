from redact import redact_emails


def test_single():
    assert redact_emails("Contact anna@example.com today") == "Contact [EMAIL] today"


def test_none():
    assert redact_emails("No address here") == "No address here"




def test_local_part_starting_with_plus_is_fully_redacted():
    assert redact_emails("Write to +news@example.com.") == "Write to [EMAIL]."


def test_empty_domain_label_is_not_an_address():
    assert redact_emails("see a@example..com") == "see a@example..com"


def test_pipe_is_not_a_tld_letter():
    assert redact_emails("see a@example.c|om") == "see a@example.c|om"


def test_empty_string():
    assert redact_emails("") == ""
