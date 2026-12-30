import json
import pytest
from docx import Document
from openpyxl import Workbook
from pptx import Presentation
import fitz
from test_auth import c
from app.services.extraction_service import extract

TEXT = {"txt": "alpha", "md": "# H\nalpha", "csv": "k\nalpha", "json": json.dumps({"k": "alpha"}),
        "html": "<p>alpha</p><script>bad()</script>", "xml": "<a><b>alpha</b></a>"}

@pytest.mark.parametrize("ext", TEXT)
def test_text_formats(tmp_path, ext):
    p = tmp_path / f"f.{ext}"; p.write_text(TEXT[ext])
    out = " ".join(s["text"] for s in extract(p))
    assert "alpha" in out and "bad()" not in out

def test_office_and_pdf(tmp_path):
    d = Document(); d.add_paragraph("alpha"); d.save(tmp_path / "f.docx")
    w = Workbook(); w.active.append(["k"]); w.active.append(["alpha"]); w.save(tmp_path / "f.xlsx")
    pr = Presentation(); s = pr.slides.add_slide(pr.slide_layouts[0]); s.shapes.title.text = "alpha"; pr.save(tmp_path / "f.pptx")
    pdf = fitz.open(); pdf.new_page().insert_text((72, 72), "alpha"); pdf.save(tmp_path / "f.pdf")
    for ext in ("docx", "xlsx", "pptx", "pdf"):
        assert "alpha" in extract(tmp_path / f"f.{ext}")[0]["text"], ext

def test_empty_and_corrupt(tmp_path):
    (tmp_path / "e.txt").write_text("  ")
    with pytest.raises(ValueError): extract(tmp_path / "e.txt")
    (tmp_path / "b.json").write_text("{")
    with pytest.raises(ValueError): extract(tmp_path / "b.json")

def test_monitoring():
    assert c.get("/health/ready").json() == {"status": "ready"}
    assert "rag_requests_total" in c.get("/metrics").text
