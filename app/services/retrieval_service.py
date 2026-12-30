import asyncio, logging, math, re, time
from collections import Counter
from functools import lru_cache
from sqlalchemy import select
from app.core.config import get_settings
from app.core.exceptions import AppError
from app.models.chunk import Chunk
from app.models.document import Document
from app.services import vector_store_service as store
from app.services.chunking_service import count_tokens
from app.services.embedding_service import embed

log = logging.getLogger("rag.retrieval")
STOP = set("a an and are as at be by for from how in is it of on or that the this to was what when where which who with".split())

class UnknownDocument(AppError): status, message = 404, "Document not found"

def tokenize(text: str) -> list[str]:
    return [w for w in re.findall(r"[\w\u0900-\u097F]+", text.lower()) if w not in STOP]

def bm25(terms: list[str], docs: list[list[str]], k1=1.5, b=0.75) -> list[int]:
    """Indexes of matching documents, best first."""
    n, avg = len(docs), (sum(map(len, docs)) / len(docs) or 1) if docs else 1
    df = Counter(t for d in docs for t in set(d))
    scores = []
    for i, d in enumerate(docs):
        tf = Counter(d)
        score = sum(math.log(1 + (n - df[t] + .5) / (df[t] + .5)) * tf[t] * (k1 + 1)
                    / (tf[t] + k1 * (1 - b + b * len(d) / avg)) for t in set(terms) if tf[t])
        if score: scores.append((score, i))
    return [i for _, i in sorted(scores, key=lambda x: -x[0])]

def rrf(rankings: list[list[str]], k=60) -> list[str]:
    scores = Counter()
    for ranking in rankings:
        for rank, item in enumerate(ranking, 1): scores[item] += 1 / (k + rank)
    return [item for item, _ in scores.most_common()]

def dot(a, b): return sum(x * y for x, y in zip(a, b))

def mmr(ids: list[str], vectors: dict, query: list[float], k: int, lam=0.7) -> list[str]:
    left, picked = list(ids), []
    while left and len(picked) < k:
        best = max(left, key=lambda i: lam * dot(query, vectors[i])
                   - (1 - lam) * max((dot(vectors[i], vectors[p]) for p in picked), default=0))
        picked.append(best); left.remove(best)
    return picked

def rewrite(query: str, history: list[str]) -> str:
    """Heuristic follow-up resolution; an LLM rewriter replaces this in Phase 7."""
    follow_up = re.search(r"\b(it|its|they|them|their|that|those|he|she)\b", query, re.I) or len(tokenize(query)) < 3
    return f"{history[-1]} {query}" if history and follow_up else query

@lru_cache
def _reranker():
    from sentence_transformers import CrossEncoder
    return CrossEncoder(get_settings().reranker_model)

def rerank(query: str, ids: list[str], rows: dict) -> list[str]:
    if get_settings().reranker_model == "none" or not ids: return ids
    scores = _reranker().predict([(query, rows[i][0].text) for i in ids])
    return [i for _, i in sorted(zip(scores, ids), key=lambda x: -x[0])]

def compress(query_vector, text: str, keep=5) -> str:
    sentences = [s for s in re.split(r"(?<=[.!?।])\s+", text) if s]
    if len(sentences) <= keep: return text
    vectors = embed(sentences)
    top = sorted(range(len(sentences)), key=lambda i: -dot(query_vector, vectors[i]))[:keep]
    return " ".join(sentences[i] for i in sorted(top))

def _search(user_id, rows: dict, o) -> list[dict]:
    query = rewrite(o.query, o.history)
    vector = embed([query])[0]
    where = {"user_id": user_id}
    if o.document_ids: where = {"$and": [where, {"document_id": {"$in": o.document_ids}}]}
    dense, sparse, vectors = [], [], {}
    if o.mode != "bm25":
        r = store.collection().query(query_embeddings=[vector], n_results=30, where=where, include=["distances", "embeddings"])
        for i, distance, v in zip(r["ids"][0], r["distances"][0], r["embeddings"][0]):
            if i in rows and 1 - distance >= o.threshold:  # rows = what SQL says this user owns
                dense.append(i); vectors[i] = list(v)
    if o.mode != "dense":
        ids, corpus = list(rows), [tokenize(c.text) for c, _ in rows.values()]
        terms = tokenize(query)
        hits = bm25(terms, corpus)
        if o.expand and hits:  # pseudo-relevance feedback
            extra = Counter(t for h in hits[:3] for t in corpus[h] if t not in terms)
            hits = bm25(terms + [t for t, _ in extra.most_common(5)], corpus)
        sparse = [ids[h] for h in hits[:30]]
    fused = rerank(query, rrf([dense, sparse])[:30], rows)
    if o.mmr and fused:
        missing = [i for i in fused if i not in vectors]
        if missing: vectors.update(zip(missing, embed([rows[i][0].text for i in missing])))
        fused = mmr(fused, vectors, vector, o.top_k * 2)
    results, seen, used = [], set(), 0
    for i in fused:
        chunk, name = rows[i]
        text = chunk.parent_text or chunk.text
        if text in seen: continue
        seen.add(text)
        if o.compress: text = compress(vector, text)
        tokens = count_tokens(text)
        if used + tokens > o.max_tokens: continue
        used += tokens
        results.append({"chunk_id": i, "document_id": chunk.document_id, "file_name": name, "page": chunk.page,
                        "section": chunk.section, "text": text, "tokens": tokens})
        if len(results) == o.top_k: break
    return results

async def search(db, user_id: str, options) -> list[dict]:
    start = time.perf_counter()
    owned = select(Document.id).where(Document.user_id == user_id)
    if options.document_ids:
        owned = owned.where(Document.id.in_(options.document_ids))
        if len((await db.scalars(owned)).all()) != len(set(options.document_ids)): raise UnknownDocument()
    q = (select(Chunk, Document.file_name).join(Document)
         .where(Document.id.in_(owned), Document.status == "indexed"))
    rows = {c.id: (c, name) for c, name in (await db.execute(q)).all()}
    results = await asyncio.to_thread(_search, user_id, rows, options) if rows else []
    log.info("retrieval", extra={"ctx": {"user_id": user_id, "results": len(results),
                                         "ms": round((time.perf_counter() - start) * 1000, 1)}})
    return results
