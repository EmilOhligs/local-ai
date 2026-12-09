from datetime import date
from dateutil import relativedelta

def add_business_days(start: date, days: int, holidays: frozenset[date] = frozenset()) -> date:
    if days < 0:
        raise ValueError("days must be non-negative")
    if days == 0:
        return start
    current = start
    while days > 0:
        current += relativedelta.relativedelta(days=1)
        if current.weekday() < 5 and current not in holidays:
            days -= 1
    return current
