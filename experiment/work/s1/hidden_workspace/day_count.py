from datetime import date

def days_30e_360(start: date, end: date) -> int:
    if start == end:
        return 0
    if end < start:
        raise ValueError("End date must be after start date")
    
    D1, M1, Y1 = start.day, start.month, start.year
    D2, M2, Y2 = end.day, end.month, end.year
    
    if D1 == 31:
        D1 = 30
    if D2 == 31:
        D2 = 30
    
    return 360 * (Y2 - Y1) + 30 * (M2 - M1) + (D2 - D1)
