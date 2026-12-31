import io, json, shutil, subprocess, tempfile
from pathlib import Path
from app.core.config import get_settings
from app.services import vision_service

def seg(text, page=None, section=None):
    return {"page": page, "section": section, "text": text.strip()}

def decode(raw: bytes) -> str:
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"): return raw.decode("utf-16")
    try: return raw.decode("utf-8-sig")
    except UnicodeDecodeError: return raw.decode("cp1252", errors="replace")

def ocr(data: bytes) -> list[str]:
    import pytesseract
    from PIL import Image, ImageOps, ImageSequence
    def prepare(frame):
        img = ImageOps.autocontrast(ImageOps.exif_transpose(frame).convert("L"))
        if img.width < 1500: img = img.resize((img.width * 2, img.height * 2))
        return img
    with Image.open(io.BytesIO(data)) as img:
        return [pytesseract.image_to_string(prepare(f), lang=get_settings().ocr_languages) for f in ImageSequence.Iterator(img)]

def pdf(p: Path):
    """Text blocks in file order (keeps columns together), tables separately, optional image descriptions."""
    import fitz
    out, described = [], 0
    with fitz.open(p) as doc:
        for i, page in enumerate(doc, 1):
            tables = page.find_tables().tables
            boxes = [fitz.Rect(t.bbox) for t in tables]
            text = "\n".join(b[4].strip() for b in page.get_text("blocks")
                             if b[6] == 0 and not any(box.intersects(b[:4]) for box in boxes))
            if not text.strip() and not tables:  # scanned page
                text = ocr(page.get_pixmap(dpi=300).tobytes("png"))[0]
            out.append(seg(text, i))
            for t in tables:
                grid = [[(c or "").replace("\n", " ") for c in r] for r in t.extract()]
                columns = [c for c in zip(*grid) if any(c)]  # drop columns with no content
                rows = (" | ".join(r) for r in zip(*columns))
                out.append(seg("\n".join(rows), i, "table"))
            for info in page.get_image_info(xrefs=True):
                box = fitz.Rect(info["bbox"])
                if described >= get_settings().vision_max_images or box.width < 150 or box.height < 100: continue
                if note := vision_service.describe(page.get_pixmap(clip=box, dpi=150).tobytes("png")):
                    out.append(seg(note, i, "figure")); described += 1
    return out

def image(p: Path):
    out = [seg(t, i) for i, t in enumerate(ocr(p.read_bytes()), 1)]
    from PIL import Image
    buf = io.BytesIO()
    with Image.open(p) as img: img.convert("RGB").save(buf, "PNG")
    if note := vision_service.describe(buf.getvalue()): out.append(seg(note, 1, "figure"))
    return out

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
    **{e: image for e in ("png", "jpg", "jpeg", "tiff")},
}

def extract(path: Path) -> list[dict]:
    segments = [s for s in PARSERS[path.suffix[1:]](path) if s["text"]]
    if not segments: raise ValueError("No text found: document is empty")
    return segments
