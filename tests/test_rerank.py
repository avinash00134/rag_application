from types import SimpleNamespace as NS
from app.core.config import get_settings
from app.services import retrieval_service as r

def test_order_and_cutoff(monkeypatch):
    scores = {"weak": 0.001, "good": 0.9, "ok": 0.4}
    monkeypatch.setattr(get_settings(), "reranker_model", "fake")
    monkeypatch.setattr(r, "_reranker", lambda: NS(predict=lambda pairs: [scores[text] for _, text in pairs]))
    rows = {name: (NS(text=name), "f.txt") for name in scores}
    monkeypatch.setattr(get_settings(), "rerank_min_score", 0.01)
    assert r.rerank("q", list(rows), rows) == ["good", "ok"]
    monkeypatch.setattr(get_settings(), "rerank_min_score", 0.95)
    assert r.rerank("q", list(rows), rows) == []