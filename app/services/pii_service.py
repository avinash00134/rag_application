import logging, re
from functools import lru_cache
from app.core.config import get_settings

log = logging.getLogger("rag.security")

def luhn(value: str) -> bool:
    d = [int(x) for x in re.sub(r"\D", "", value)][::-1]
    return (sum(d[0::2]) + sum(sum(divmod(2 * x, 10)) for x in d[1::2])) % 10 == 0

# order matters: longer and more specific patterns first
PATTERNS = {
    "EMAIL": r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+",
    "CREDIT_CARD": r"(?<!\d)(?:\d{4}([ -])\d{4}\1\d{4}\1\d{4}|3[47]\d{2}[ -]?\d{6}[ -]?\d{5}|\d{13,19})(?!\d)",
    "BANK_ACCOUNT": r"(?i)(?<=account number )\d{9,18}|(?<=account no\. )\d{9,18}|(?<=a/c )\d{9,18}",
    "IFSC": r"\b[A-Z]{4}0[A-Z0-9]{6}\b",
    "AADHAAR": r"(?<!\d)[2-9]\d{3}[ -]?\d{4}[ -]?\d{4}(?!\d)",
    "PAN": r"\b[A-Z]{5}\d{4}[A-Z]\b",
    "GOV_ID": r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)",
    "PHONE": r"(?<![\w-])(?:\+\d{1,3}[ -]?)?(?:\(\d{3}\)[ -]?\d{3}[ -]?\d{4}|\d{5}[ -]?\d{5}|\d{3}[ -]?\d{3}[ -]?\d{4})(?![\w-])",
}

def _mask_cards(text: str, pattern: str, found: dict) -> str:
    """A failed candidate must not hide a real card that starts inside it."""
    rx, pos = re.compile(pattern), 0
    while m := rx.search(text, pos):
        if luhn(m.group()):
            found["CREDIT_CARD"] = found.get("CREDIT_CARD", 0) + 1
            text = f"{text[:m.start()]}[CREDIT_CARD_REDACTED]{text[m.end():]}"
        pos = m.start() + 1
    return text

@lru_cache
def _presidio():
    from presidio_analyzer import AnalyzerEngine
    return AnalyzerEngine()

def mask(text: str) -> str:
    s = get_settings()
    enabled, found = set(s.pii_entities.split(",")), {}
    for name, pattern in PATTERNS.items():
        if name not in enabled: continue
        if name == "CREDIT_CARD":
            text = _mask_cards(text, pattern, found)
            continue
        def replace(m):
            found[name] = found.get(name, 0) + 1
            return f"[{name}_REDACTED]"
        text = re.sub(pattern, replace, text)
    if s.use_presidio:  # names and addresses need NER
        hits = _presidio().analyze(text=text, language="en", entities=["PERSON", "LOCATION"], score_threshold=0.6)
        for h in sorted(hits, key=lambda h: -h.start):
            found[h.entity_type] = found.get(h.entity_type, 0) + 1
            text = f"{text[:h.start]}[{h.entity_type}_REDACTED]{text[h.end:]}"
    if found: log.info("pii_masked", extra={"ctx": {"counts": found}})  # never the values
    return text
