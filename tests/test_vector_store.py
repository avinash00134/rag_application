from types import SimpleNamespace as N
import pytest
from app.core.config import get_settings
from app.services import vector_store_service as store
from app.services.embedding_service import embed

@pytest.mark.parametrize("backend", ["chroma", "qdrant"])
def test_backends_isolate_users(backend, monkeypatch, tmp_path):
    monkeypatch.setattr(get_settings(), "vector_store", backend)
    monkeypatch.setattr(get_settings(), "qdrant_path", str(tmp_path))
    store.client.cache_clear()
    doc = N(id=f"d-{backend}", user_id=f"u-{backend}", file_name="a.txt")
    store.upsert(doc, [N(id=f"d-{backend}:0", section=None, text="alpha", page=None)])
    vector = embed(["alpha"])[0]
    assert store.search(vector, doc.user_id, [])[0][0] == f"d-{backend}:0"
    assert store.search(vector, "someone-else", []) == [] and store.count(doc.user_id) == 1
    store.delete(document_id=doc.id)
    assert store.count(doc.user_id) == 0
    store.client.cache_clear()
