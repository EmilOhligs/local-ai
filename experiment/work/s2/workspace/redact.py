import re

def redact_emails(text: str) -> str:
    email_pattern = r'(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}(?![A-Za-z0-9-])'
    return re.sub(email_pattern, '[EMAIL]', text)
