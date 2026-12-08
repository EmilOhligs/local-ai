from datetime import date

def parse_german_date(text: str) -> date:
    text = text.strip()
    try:
        return date.fromisoformat(text.replace('.', '-'))
    except ValueError:
        raise ValueError("Invalid date format")

test_valid()
test_invalid()
