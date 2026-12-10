from datetime import date
import re

def parse_german_date(text: str) -> date:
    text = text.strip()
    m = re.fullmatch(r'([0-9]{1,2})\.([0-9]{1,2})\.([0-9]{4})', text)
    if not m:
        raise ValueError("Invalid date format")
    
    day, month, year = map(int, m.groups())
    try:
        return date(year, month, day)
    except ValueError:
        raise ValueError("Invalid date")
