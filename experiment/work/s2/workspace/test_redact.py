from redact import redact_emails


def test_single():
    assert redact_emails("Contact anna@example.com today") == "Contact [EMAIL] today"


def test_none():
    assert redact_emails("No address here") == "No address here"





def test_subdomain_and_final_period():
    assert redact_emails("Mail anna@mail.example.com.") == "Mail [EMAIL]."


def test_two_addresses_and_punctuation():
    text = "first.last@example.de, b_c%d@x-y.co.uk!"
    assert redact_emails(text) == "[EMAIL], [EMAIL]!"


def test_pipe_is_not_part_of_tld():
    assert redact_emails("x a@b.c|d y") == "x a@b.c|d y"


def test_local_part_may_start_with_plus():
    assert redact_emails("Write to +anna@example.com now") == "Write to [EMAIL] now"


def test_empty():
    assert redact_emails("") == ""
