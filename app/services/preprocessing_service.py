import re, unicodedata
from collections import Counter

def clean(text: str) -> str:
    text = unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\x00", "")
    text = re.sub(r"(?<=[a-z])-\n(?=[a-z])", "", text)  # OCR/PDF hyphenation
    return re.sub(r"\n{3,}", "\n\n", re.sub(r"[ \t\u00a0]+", " ", text)).strip()

def preprocess(segments: list[dict]) -> list[dict]:
    pages = [s["text"].splitlines() for s in segments if s["page"] and s["text"]]
    repeated = set()
    if len(pages) >= 3:  # running headers/footers appear on most pages
        edges = Counter(line for p in pages for line in {p[0], p[-1]})
        repeated = {line for line, n in edges.items() if n > len(pages) * 0.6}
    out = []
    for s in segments:
        lines = s["text"].splitlines()
        if s["page"] and lines:
            if lines[0] in repeated: lines = lines[1:]
            if lines and lines[-1] in repeated: lines = lines[:-1]
        if text := clean("\n".join(lines)): out.append({**s, "text": text})
    return out
