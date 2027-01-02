import re, uuid
from functools import lru_cache
from app.core.config import get_settings
from app.services.embedding_service import embed, indexed_text, model_version

def _name() -> str:  # v2: title and heading are part of the embedded text
    return re.sub(r"[^a-zA-Z0-9]+", "-", f"rag-v2-{model_version()}").strip("-")[:60]

@lru_cache
def client():
    s = get_settings()
    if s.vector_store == "qdrant":
        from qdrant_client import QdrantClient
        return QdrantClient(url=s.qdrant_url) if s.qdrant_url else QdrantClient(path=s.qdrant_path)
    import chromadb
    from chromadb.config import Settings
    opts = Settings(anonymized_telemetry=False)
    if s.chroma_host: return chromadb.HttpClient(host=s.chroma_host, port=s.chroma_port, settings=opts)
    return chromadb.PersistentClient(path=s.chroma_persist_directory, settings=opts)

def _chroma():
    return client().get_or_create_collection(_name(), metadata={"hnsw:space": "cosine"}, embedding_function=None)

def _qdrant() -> bool: return get_settings().vector_store == "qdrant"

def _filter(user_id=None, document_ids=None):
    from qdrant_client import models as m
    must = []
    if user_id: must.append(m.FieldCondition(key="user_id", match=m.MatchValue(value=user_id)))
    if document_ids: must.append(m.FieldCondition(key="document_id", match=m.MatchAny(any=document_ids)))
    if not must: raise ValueError("Refusing an unfiltered operation")
    return m.Filter(must=must)

def delete(user_id: str | None = None, document_id: str | None = None):
    """Clears every model's collection, so no old vectors survive a model change."""
    if not (user_id or document_id): raise ValueError("Refusing an unfiltered operation")
    if _qdrant():
        from qdrant_client import models as m
        where = m.FilterSelector(filter=_filter(user_id, [document_id] if document_id else None))
        for c in client().get_collections().collections:
            if c.name.startswith("rag-"): client().delete(c.name, points_selector=where)
        return
    for c in client().list_collections():
        name = getattr(c, "name", c)
        if name.startswith("rag-"):
            client().get_collection(name, embedding_function=None).delete(
                where={"user_id": user_id} if user_id else {"document_id": document_id})

def upsert(doc, chunks: list) -> None:
    vectors = embed([indexed_text(doc.file_name, c.section, c.text) for c in chunks])
    delete(document_id=doc.id)
    meta = [{k: v for k, v in {"user_id": doc.user_id, "document_id": doc.id, "chunk_id": c.id, "page": c.page,
             "section": c.section, "embedding_model": model_version()}.items() if v is not None} for c in chunks]
    if _qdrant():
        from qdrant_client import models as m
        if not client().collection_exists(_name()):
            client().create_collection(_name(), vectors_config=m.VectorParams(size=len(vectors[0]), distance=m.Distance.COSINE))
    for i in range(0, len(chunks), 100):
        ids = [c.id for c in chunks[i:i + 100]]
        if _qdrant():
            client().upsert(_name(), points=[m.PointStruct(id=str(uuid.uuid5(uuid.NAMESPACE_URL, c)), vector=v, payload=p)
                                             for c, v, p in zip(ids, vectors[i:i + 100], meta[i:i + 100])])
        else:
            _chroma().upsert(ids=ids, embeddings=vectors[i:i + 100], metadatas=meta[i:i + 100])

def search(vector: list[float], user_id: str, document_ids: list[str], limit=30) -> list[tuple]:
    """(chunk_id, cosine similarity, vector), best first. Always filtered by user or document."""
    if not (user_id or document_ids): raise ValueError("Refusing an unfiltered search")
    if _qdrant():
        if not client().collection_exists(_name()): return []
        points = client().query_points(_name(), query=vector, query_filter=_filter(user_id, document_ids),
                                       limit=limit, with_vectors=True, with_payload=True).points
        return [(p.payload["chunk_id"], p.score, p.vector) for p in points]
    wanted = {"document_id": {"$in": document_ids}}
    where = wanted if not user_id else {"$and": [{"user_id": user_id}, wanted]} if document_ids else {"user_id": user_id}
    r = _chroma().query(query_embeddings=[vector], n_results=limit, where=where, include=["distances", "embeddings"])
    return [(i, 1 - d, list(v)) for i, d, v in zip(r["ids"][0], r["distances"][0], r["embeddings"][0])]

def count(user_id: str) -> int:
    if _qdrant():
        return client().count(_name(), count_filter=_filter(user_id), exact=True).count if client().collection_exists(_name()) else 0
    return len(_chroma().get(where={"user_id": user_id}, include=[])["ids"])
