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

# Fix for undefined names
def test_valid():
    assert parse_german_date("01.02.2026") == date(2026, 2, 1)

def test_invalid():
    with pytest.raises(ValueError):
        parse_german_date("2026-02-01")
    with pytest.raises(ValueError):
        parse_german_date("31.04.2026")
