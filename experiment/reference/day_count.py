from datetime import date


def days_30e_360(start: date, end: date) -> int:
    if end < start:
        raise ValueError("end before start")
    d1 = min(start.day, 30)
    d2 = min(end.day, 30)
    return 360 * (end.year - start.year) + 30 * (end.month - start.month) + (d2 - d1)
