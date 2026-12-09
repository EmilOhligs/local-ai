from datetime import date

def parse_german_date(text: str) -> date:
    text = text.strip()
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise ValueError("Invalid date format")

# Remove these lines as they are not part of the function
# test_valid()
# test_invalid()
