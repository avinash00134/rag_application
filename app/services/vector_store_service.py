import re
from functools import lru_cache
import chromadb
from chromadb.config import Settings as ChromaSettings
from app.core.config import get_settings
from app.services.embedding_service import embed, model_version

@lru_cache
def client():
    s, opts = get_settings(), ChromaSettings(anonymized_telemetry=False)
    if s.chroma_host: return chromadb.HttpClient(host=s.chroma_host, port=s.chroma_port, settings=opts)
    return chromadb.PersistentClient(path=s.chroma_persist_directory, settings=opts)

def collection():  # one per embedding model; user_id and document_id metadata isolate data
    name = re.sub(r"[^a-zA-Z0-9]+", "-", f"rag-{model_version()}").strip("-")[:60]
    return client().get_or_create_collection(name, metadata={"hnsw:space": "cosine"}, embedding_function=None)

def delete(**where):  # user_id=... or document_id=...
    collection().delete(where=where)

def upsert(doc, chunks: list) -> None:
    vectors = embed([c.text for c in chunks])
    delete(document_id=doc.id)
    for i in range(0, len(chunks), 100):
        batch = chunks[i:i + 100]
        collection().upsert(
            ids=[c.id for c in batch], embeddings=vectors[i:i + 100], documents=[c.text for c in batch],
            metadatas=[{k: v for k, v in {
                "user_id": doc.user_id, "document_id": doc.id, "file_name": doc.file_name, "page": c.page,
                "section": c.section, "file_type": doc.file_type, "created_at": doc.created_at.isoformat(),
                "embedding_model": model_version()}.items() if v is not None} for c in batch])
