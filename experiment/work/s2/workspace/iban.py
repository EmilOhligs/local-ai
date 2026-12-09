def iban_is_valid(iban: str) -> bool:
    iban = iban.replace(" ", "").upper()
    if not (15 <= len(iban) <= 34):
        return False
    if not iban[:2].isalpha() or not iban[2:4].isdigit() or not iban[4:].isalnum():
        return False
    iban = iban[4:] + iban[:4]
    iban = ''.join(str(int(c, 36)) if c.isalpha() else c for c in iban)
    return int(iban) % 97 == 1
