import re
from datetime import date

PATTERN = re.compile(r"(\d{1,2})\.(\d{1,2})\.(\d{4})")


def parse_german_date(text: str) -> date:
    match = PATTERN.fullmatch(text.strip())
    if not match:
        raise ValueError(f"not a German date: {text!r}")
    day, month, year = (int(g) for g in match.groups())
    return date(year, month, day)
