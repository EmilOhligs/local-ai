from redact import redact_emails


def test_single():
    assert redact_emails("Contact anna@example.com today") == "Contact [EMAIL] today"


def test_none():
    assert redact_emails("No address here") == "No address here"




def test_subdomains():
    assert redact_emails("Mail a@mail.example.com.") == "Mail [EMAIL]."
    assert redact_emails("x first.last@dept.uni-koeln.co.uk y") == "x [EMAIL] y"


def test_multiple_and_punctuation():
    assert redact_emails("a@b.de, c_d@e-f.org; done") == "[EMAIL], [EMAIL]; done"


def test_local_part_special_chars():
    assert redact_emails("+tag@example.com") == "[EMAIL]"
    assert redact_emails("x%y-z@example.com") == "[EMAIL]"


def test_pipe_is_not_tld():
    assert redact_emails("x@b.c|de") == "x@b.c|de"


def test_empty():
    assert redact_emails("") == ""
