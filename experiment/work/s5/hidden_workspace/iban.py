def iban_is_valid(iban: str) -> bool:
    # Remove spaces and convert to uppercase
    iban = iban.replace(" ", "").upper()
    
    # Check length
    if not (15 <= len(iban) <= 34):
        return False
    
    # Move the first four characters to the end
    iban = iban[4:] + iban[:4]
    
    # Replace each letter by two digits
    iban_digits = ''.join(str(ord(char) - 55) if char.isalpha() else char for char in iban)
    
    # Check modulo 97
    return int(iban_digits) % 97 == 1
