def iban_is_valid(iban: str) -> bool:
    # Remove spaces
    iban = iban.replace(" ", "")
    
    # Check if the string is ASCII
    if not iban.isascii():
        return False
    
    # Convert to uppercase
    iban = iban.upper()
    
    # Check length and ASCII alphanumeric
    if not (15 <= len(iban) <= 34) or not iban.isalnum():
        return False
    
    # Check country code and check digits
    if not iban[:2].isalpha() or not iban[2:4].isdigit():
        return False
    
    # Move the first four characters to the end
    iban = iban[4:] + iban[:4]
    
    # Replace each letter by two digits
    iban_digits = ''.join(str(int(c, 36)) if c.isalpha() else c for c in iban)
    
    # Check modulo 97
    return int(iban_digits) % 97 == 1
