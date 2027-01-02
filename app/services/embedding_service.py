from langsmith import traceable
import hashlib, math
from functools import lru_cache
from app.core.config import get_settings
from app.services.pii_service import mask

@lru_cache
def _model():
    s = get_settings()
    if s.embedding_provider == "openai":
        from openai import OpenAI
        client = OpenAI(api_key=s.openai_api_key, max_retries=5, timeout=60)  # backoff on 429/5xx
        return lambda texts: [d.embedding for d in client.embeddings.create(model=s.embedding_model, input=texts).data]
    if s.embedding_provider == "huggingface":
        from sentence_transformers import SentenceTransformer
        model = SentenceTransformer(s.embedding_model)
        return lambda texts: model.encode(texts, normalize_embeddings=True).tolist()
    if s.embedding_provider == "hash":  # offline, for tests only: no semantic meaning
        def hashed(texts):
            out = []
            for t in texts:
                v = [b - 127.5 for b in hashlib.sha256(t.encode()).digest()]
                norm = math.hypot(*v); out.append([x / norm for x in v])
            return out
        return hashed
    raise ValueError("Unknown embedding provider")

def model_version() -> str:
    s = get_settings()
    return f"{s.embedding_provider}:{s.embedding_model}"

@traceable(run_type="embedding", name="embed", process_inputs=lambda i: {"texts": len(i["texts"]), "kind": i.get("kind", "document")},
           process_outputs=lambda o: {"vectors": len((o.get("output") if isinstance(o, dict) else o) or [])})
def embed(texts: list[str], kind: str = "document") -> list[list[float]]:
    """One model for both sides; kind selects the query or document prefix."""
    s = get_settings()
    prefix = s.embedding_query_prefix if kind == "query" else s.embedding_document_prefix
    if get_settings().embedding_provider == "openai": texts = [mask(t) for t in texts]  # third party
    texts = [prefix + t for t in texts]
    vectors = []
    for i in range(0, len(texts), 64): vectors += _model()(texts[i:i + 64])
    if len(vectors) != len(texts) or len({len(v) for v in vectors}) > 1:
        raise ValueError("Embedding dimension or count mismatch")
    return vectors

def indexed_text(title: str | None, section: str | None, text: str) -> str:
    """What gets embedded and reranked: the chunk with its document title and heading."""
    return "\n".join(filter(None, [" | ".join(filter(None, [title, section])), text]))