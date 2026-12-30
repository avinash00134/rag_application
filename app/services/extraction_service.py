import io, json, shutil, subprocess, tempfile
from pathlib import Path

def seg(text, page=None, section=None):
    return {"page": page, "section": section, "text": text.strip()}

def decode(raw: bytes) -> str:
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"): return raw.decode("utf-16")
    try: return raw.decode("utf-8-sig")
    except UnicodeDecodeError: return raw.decode("cp1252", errors="replace")

def ocr(data: bytes) -> list[str]:
    import pytesseract
    from PIL import Image, ImageSequence
    with Image.open(io.BytesIO(data)) as img:
        return [pytesseract.image_to_string(f.convert("RGB")) for f in ImageSequence.Iterator(img)]

def pdf(p: Path):
    import fitz
    with fitz.open(p) as doc:
        return [seg(t if (t := page.get_text().strip()) else ocr(page.get_pixmap(dpi=200).tobytes("png"))[0], i)
                for i, page in enumerate(doc, 1)]

def docx(p: Path):
    from docx import Document
    from docx.table import Table
    out, heading = [], None
    for item in Document(p).iter_inner_content():
        if isinstance(item, Table):
            out.append(seg("\n".join(" | ".join(c.text for c in r.cells) for r in item.rows), section=heading))
        else:
            if item.style.name.startswith("Heading"): heading = item.text
            out.append(seg(item.text, section=heading))
    return out

def doc(p: Path):
    office = shutil.which("soffice")
    if not office: raise ValueError("LibreOffice (soffice) is required for .doc files")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([office, "--headless", "--convert-to", "docx", "--outdir", tmp, str(p)],
                       check=True, timeout=120, capture_output=True)
        return docx(Path(tmp) / f"{p.stem}.docx")

def pptx(p: Path):
    from pptx import Presentation
    out = []
    for i, slide in enumerate(Presentation(p).slides, 1):
        parts = [s.text_frame.text for s in slide.shapes if s.has_text_frame]
        parts += [" | ".join(c.text for c in r.cells) for s in slide.shapes if s.has_table for r in s.table.rows]
        out.append(seg("\n".join(parts), i))
    return out

def sheets(p: Path):
    import pandas as pd
    frames = {None: pd.read_csv(io.StringIO(decode(p.read_bytes())), dtype=str)} if p.suffix == ".csv" \
        else pd.read_excel(p, sheet_name=None, dtype=str)
    return [seg(f.fillna("").to_csv(index=False, sep="|"), section=n) for n, f in frames.items() if len(f.columns)]

def flatten(v, path=""):
    if isinstance(v, (dict, list)):
        for k, x in (v.items() if isinstance(v, dict) else enumerate(v)):
            yield from flatten(x, f"{path}.{k}" if path else str(k))
    else: yield f"{path}: {v}"

def html(p: Path):
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(decode(p.read_bytes()), "html.parser")
    for tag in soup(["script", "style", "noscript"]): tag.decompose()
    return [seg(soup.get_text("\n", strip=True))]

def markdown(p: Path):
    out, heading, buf, fenced = [], None, [], False
    for line in decode(p.read_bytes()).splitlines():
        if line.startswith("```"): fenced = not fenced
        if line.startswith("#") and not fenced:
            out.append(seg("\n".join(buf), section=heading)); heading, buf = line.lstrip("# "), []
        buf.append(line)
    return out + [seg("\n".join(buf), section=heading)]

def xml(p: Path):
    from defusedxml.ElementTree import fromstring
    return [seg("\n".join(f"{e.tag}: {e.text.strip()}" for e in fromstring(p.read_bytes()).iter() if e.text and e.text.strip()))]

PARSERS = {
    "pdf": pdf, "docx": docx, "doc": doc, "pptx": pptx, "csv": sheets, "xlsx": sheets, "xls": sheets,
    "html": html, "md": markdown, "xml": xml,
    "txt": lambda p: [seg(decode(p.read_bytes()))],
    "json": lambda p: [seg("\n".join(flatten(json.loads(decode(p.read_bytes())))))],
    **{e: lambda p: [seg(t, i) for i, t in enumerate(ocr(p.read_bytes()), 1)] for e in ("png", "jpg", "jpeg", "tiff")},
}

def extract(path: Path) -> list[dict]:
    segments = [s for s in PARSERS[path.suffix[1:]](path) if s["text"]]
    if not segments: raise ValueError("No text found: document is empty")
    return segments
