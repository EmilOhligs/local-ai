from datetime import date

def parse_german_date(text: str) -> date:
    text = text.strip()
    try:
        return date.fromisoformat(text)
    except ValueError:
        pass
    
    try:
        return date.fromisoformat(f"2000-{text[3:5]}-{text[:2]}")
    except ValueError:
        pass
    
    raise ValueError("Invalid date format")
