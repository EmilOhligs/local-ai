from decimal import Decimal

def parse_amount(text: str) -> Decimal:
    text = text.strip()
    if not text:
        raise ValueError("Invalid input: empty string")

    if text.endswith(" €"):
        text = text[:-2]

    if "," not in text:
        if "." in text:
            raise ValueError("Invalid input: dot as decimal separator")
        return Decimal(text)

    integer_part, decimal_part = text.split(",", 1)
    if len(decimal_part) != 2:
        raise ValueError("Invalid input: decimal part must have exactly two digits")

    if "." in integer_part:
        if len(integer_part.split(".")) != 2:
            raise ValueError("Invalid input: wrong grouping")
        integer_part = integer_part.replace(".", "")

    if not integer_part.isdigit():
        raise ValueError("Invalid input: non-digit characters in integer part")

    return Decimal(f"{integer_part}.{decimal_part}")
