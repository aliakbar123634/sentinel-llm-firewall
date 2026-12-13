import re

class PIIRule:
    def __init__ (self, pii_type,pattern,replacement ):
        self.pii_type=pii_type
        self.pattern=re.compile(pattern)
        self.replacement=replacement


# 1. API Keys & Secrets (OpenAI, Groq, AWS, Bearer tokens)
PIIRule1=PIIRule(
    pii_type="API_KEY",
        pattern=re.compile(
            r"\b(sk-[a-zA-Z0-9_-]{16,}|gsk_[a-zA-Z0-9_-]{16,}|AKIA[0-9A-Z]{16})\b"
        ),
    replacement="[REDACTED_API_KEY]",
)

# 2. Email Address
PIIRule2=PIIRule(
    pii_type="EMAIL",
        pattern=re.compile(
            r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
        ),
        replacement="[REDACTED_EMAIL]",

)

# 3. Pakistani CNIC (Dashed format: 31202-1234567-1)
PIIRule3=PIIRule(
    pii_type="CNIC",
        pattern=re.compile(r"\b\d{5}-\d{7}-\d\b"),
        replacement="[REDACTED_CNIC]",
)

# 4. Credit / Debit Cards (14-16 digits with optional spaces or dashes)
PIIRule4=PIIRule(
    pii_type="CARD",
        pattern=re.compile(
            r"(?<!\d)(?:\d{4}[-\s]?){3}\d{2,4}(?!\d)"
        ),
        replacement="[REDACTED_CARD]",
)

# 5. Pakistani CNIC (Un-dashed 13 digits: 3120212345671)

PIIRule5=PIIRule(
    pii_type="CNIC",
        pattern=re.compile(r"(?<!\d)\d{13}(?!\d)"),
        replacement="[REDACTED_CNIC]",
)

# 6. Pakistani Mobile Numbers (+923001234567, +92 300 1234567, 0300-1234567, 03001234567)
PIIRule6=PIIRule(
    pii_type="PHONE",
    pattern=re.compile(
        r"(?:(?<!\d)\+92|(?<!\d)0)[-\s]?3\d{2}[-\s]?\d{7}(?!\d)"
    ),
    replacement="[REDACTED_PHONE]",
)

PII_RULES=[PIIRule1,PIIRule2,PIIRule3,PIIRule4,PIIRule5,PIIRule6]

def redact_pii(text:str)->dict:
    """
    Text mein se sensitive PII (CNIC, Phone, Email, Card, API Key) ko detect aur mask karta hai.
    """    
    redacted_text = text  
    pii_found=[]
    for rule in PII_RULES:
        if rule.pattern.search(redacted_text):
            if rule.pii_type not in pii_found:
                pii_found.append(rule.pii_type)
            redacted_text = rule.pattern.sub(rule.replacement, redacted_text)
    return {
        "redacted_text": redacted_text,
        "pii_found": pii_found,
        "has_pii": len(pii_found) > 0,
    }            



# --- Day 5 Done-Check Test Script ---
if __name__ == "__main__":
    test_cases = [
        # Case 1: Mixed Pakistani PII (Dashed CNIC + Mobile + Email)
        "Mera naam Hamza hai, CNIC 31202-1234567-1, phone +923001234567 aur email hamza.dev@gmail.com hai.",
        # Case 2: Un-dashed CNIC + Local 03 format phone
        "Account verify karo: cnic 3120212345671 mobile 0301-7654321",
        # Case 3: Credit Card + Groq API Key
        "Mera card 4532 1234 5678 9010 hai aur Groq key gsk_abc123XYZ9876543210secret hai.",
        # Case 4: Normal text with safe numbers (False positive check)
        "Year 2026 mein Rs. 5000 ka course hai aur laptop mein 8 GB RAM aur 256 GB SSD hai.",
    ]

    for i, text in enumerate(test_cases, 1):
        result = redact_pii(text)
        print(f"--- Test {i} ---")
        print(f"Original : {text}")
        print(f"Redacted : {result['redacted_text']}")
        print(f"PII Found: {result['pii_found']} (has_pii={result['has_pii']})\n")
