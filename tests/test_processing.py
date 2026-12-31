import socket
from types import SimpleNamespace as N
import fitz, pytest
from app.core.config import get_settings
from app.services import malware_service as m, vision_service
from app.services.extraction_service import extract

def test_pdf_table_and_figure(tmp_path, monkeypatch):
    doc = fitz.open(); page = doc.new_page()
    page.insert_text((72, 60), "Quarterly report")
    for y in (100, 130, 160): page.draw_line((72, y), (372, y))
    for x in (72, 222, 372): page.draw_line((x, 100), (x, 160))
    for x, y, t in ((80, 120, "city"), (230, 120, "sales"), (80, 150, "Patna"), (230, 150, "42")): page.insert_text((x, y), t)
    pix = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, 50, 50)); pix.clear_with(128)
    page.insert_image(fitz.Rect(72, 200, 372, 400), pixmap=pix)
    doc.save(tmp_path / "t.pdf")
    monkeypatch.setattr(vision_service, "describe", lambda png: "A bar chart")
    out = {s["section"]: s["text"] for s in extract(tmp_path / "t.pdf")}
    assert out["table"] == "city | sales\nPatna | 42" and out["figure"] == "A bar chart"
    assert "Quarterly report" in out[None] and "Patna" not in out[None]

@pytest.mark.parametrize("reply,error", [(b"stream: OK\0", None), (b"stream: Eicar FOUND\0", m.Infected), (None, m.ScannerDown)])
def test_scan(monkeypatch, reply, error):
    class Sock:
        def __enter__(self): return self
        def __exit__(self, *a): pass
        def sendall(self, b): pass
        def recv(self, n): return reply
    def connect(*a, **k):
        if reply is None: raise OSError
        return Sock()
    monkeypatch.setattr(get_settings(), "clamav_host", "scanner")
    monkeypatch.setattr(socket, "create_connection", connect)
    if error:
        with pytest.raises(error): m.scan(b"data")
    else: m.scan(b"data")
