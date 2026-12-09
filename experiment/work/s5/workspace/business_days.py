from datetime import date

def add_business_days(start: date, days: int, holidays: frozenset[date] = frozenset()) -> date:
    if days < 0:
        raise ValueError("days must be non-negative")
    current = start
    while days > 0:
        current += date(1, 1, 1)  # Move to the next day
        if current.weekday() < 5 and current not in holidays:
            days -= 1
    return current
