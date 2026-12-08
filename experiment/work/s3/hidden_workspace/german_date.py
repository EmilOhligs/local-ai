from datetime import date

def parse_german_date(text: str) -> date:
    text = text.strip()
    try:
        return date.fromisoformat(text)
    except ValueError:
        pass
    
    try:
        return date.fromisoformat(f"{text[:2]}.{text[3:5]}.{text[6:]}")
    except ValueError:
        raise ValueError("Invalid date format")

test_valid()
test_invalid()
