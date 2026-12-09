from datetime import date

def add_business_days(start: date, days: int, holidays: frozenset[date] = frozenset()) -> date:
    if days < 0:
        raise ValueError("Number of days cannot be negative")
    
    current_date = start
    business_days_counted = 0
    
    while business_days_counted < days:
        current_date += date(1, 1, 1)  # Move to the next day
        if current_date.weekday() < 5 and current_date not in holidays:
            business_days_counted += 1
    
    return current_date
