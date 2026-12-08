from decimal import Decimal

def parse_amount(text: str) -> Decimal:
    text = text.strip()
    if not text:
        raise ValueError("Invalid input: empty string")

    if text.endswith(" €"):
        text = text[:-2]

    if not ("," in text or "." in text):
        raise ValueError("Invalid input: no decimal point found")

    if "," in text:
        integer_part, decimal_part = text.split(",", 1)
    else:
        integer_part, decimal_part = text.split(".", 1)

    if len(decimal_part) != 2:
        raise ValueError("Invalid input: decimal part must have exactly two digits")

    if not integer_part.isdigit():
        if not (integer_part.startswith("-") and integer_part[1:].isdigit()):
            raise ValueError("Invalid input: integer part must be digits or a negative number")

    if "." in integer_part:
        groups = integer_part.split(".")
        if len(groups[0]) > 3 or any(len(group) != 3 for group in groups[1:]):
            raise ValueError("Invalid input: wrong grouping of integer part")

    return Decimal(f"{integer_part.replace('.', '')}.{decimal_part}")
