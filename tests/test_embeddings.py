from app.core.config import get_settings
from app.services import vector_store_service as store
from app.services.embedding_service import embed

def test_query_prefix(monkeypatch):
    monkeypatch.setattr(get_settings(), "embedding_query_prefix", "query: ")
    assert embed(["a"], "query") == embed(["query: a"])
    assert embed(["a"], "query") != embed(["a"])

def test_delete_reaches_old_model_collections():
    old = store.client().get_or_create_collection("rag-old-model", embedding_function=None)
    old.add(ids=["1"], embeddings=[[1.0, 0.0]], metadatas=[{"user_id": "gone"}])
    store.delete(user_id="gone")
    assert old.count() == 0
