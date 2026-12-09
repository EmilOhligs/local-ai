from datetime import date

def parse_german_date(text: str) -> date:
    text = text.strip()
    try:
        return date.fromisoformat(date.fromisoformat(text).strftime("%Y-%m-%d"))
    except ValueError:
        raise ValueError("Invalid date format")

test_valid()
test_invalid()
