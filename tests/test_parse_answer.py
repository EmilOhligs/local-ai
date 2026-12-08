import pytest

from runner import parse_answer

VALID = """CHECKLIST:
- Signature: kept
- Errors: ValueError
<<<FILE duration.py>>>
def parse_duration(text: str) -> int:
    return 0
<<<END>>>
"""


def test_valid_answer():
    checklist, code = parse_answer(VALID, "duration.py")
    assert checklist == "- Signature: kept\n- Errors: ValueError"
    assert code == "def parse_duration(text: str) -> int:\n    return 0\n"


def test_trailing_whitespace_after_end_is_ok():
    _, code = parse_answer(VALID.rstrip() + "\n\n  \n", "duration.py")
    assert code.endswith("return 0\n")


def test_missing_checklist_gives_empty_checklist():
    answer = VALID.split("\n", 3)[3]
    checklist, _ = parse_answer(answer, "duration.py")
    assert checklist == ""


@pytest.mark.parametrize(
    "answer, reason",
    [
        ("CHECKLIST:\n- nothing\n", "no file block"),
        (VALID.replace("<<<END>>>", ""), "END missing"),
        (VALID.replace("duration.py", "other.py"), "wrong path"),
        (VALID.replace("duration.py", "../duration.py"), "path outside"),
        (
            VALID.replace("def parse", "```python\ndef parse").replace(
                "<<<END>>>", "```\n<<<END>>>"
            ),
            "Markdown fence in the code",
        ),
        ("```\n" + VALID + "```\n", "Markdown fence around the answer"),
        ("CHECKLIST:\n<<<FILE duration.py>>>\n  \n<<<END>>>\n", "empty content"),
        (VALID + "I hope this helps!\n", "text after END"),
        (VALID + "<<<FILE duration.py>>>\nx = 1\n<<<END>>>\n", "second block"),
    ],
)
def test_invalid_answer(answer, reason):
    with pytest.raises(ValueError) as error:
        parse_answer(answer, "duration.py")
    assert str(error.value), reason
