import re

def redact_emails(text: str) -> str:
    email_pattern = re.compile(r'(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}')
    return email_pattern.sub('[EMAIL]', text)
