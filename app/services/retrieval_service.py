from app.services.access_service import readable
from langsmith import traceable
import asyncio, logging, math, re, time
from collections import Counter
from functools import lru_cache
from sqlalchemy import func, literal_column, select
from app.core.config import get_settings
from app.core.exceptions import AppError
from app.models.chunk import Chunk
from app.models.document import Document
from app.services import vector_store_service as store
from app.services.chunking_service import count_tokens
from app.services.embedding_service import embed, indexed_text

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
    import torch
    # sigmoid keeps every model's scores in 0..1; 512 is this model's input limit
    return CrossEncoder(get_settings().reranker_model, max_length=512, activation_fn=torch.nn.Sigmoid())

@traceable(name="rerank", process_inputs=lambda i: {"query": i["query"], "candidates": len(i["ids"])},
           process_outputs=lambda o: {"kept": len((o.get("output") if isinstance(o, dict) else o) or [])})
def rerank(query: str, ids: list[str], rows: dict) -> list[str]:
    s = get_settings()
    if s.reranker_model == "none" or not ids: return ids
    scores = _reranker().predict([(query, indexed_text(None, getattr(rows[i][0], "section", None), rows[i][0].text)) for i in ids])
    ranked = sorted(zip(scores, ids), key=lambda x: -x[0])
    kept = [i for score, i in ranked if score >= s.rerank_min_score]
    log.info("rerank", extra={"ctx": {"candidates": len(ids), "kept": len(kept), "top_score": round(float(ranked[0][0]), 4)}})
    return kept

def compress(query_vector, text: str, keep=5) -> str:
    sentences = [s for s in re.split(r"(?<=[.!?।])\s+", text) if s]
    if len(sentences) <= keep: return text
    vectors = embed(sentences)
    top = sorted(range(len(sentences)), key=lambda i: -dot(query_vector, vectors[i]))[:keep]
    return " ".join(sentences[i] for i in sorted(top))

async def keyword_search(db, allowed, query: str, expand: bool, limit=30) -> list[str]:
    """PostgreSQL full-text search on an index. SQLite (tests, dev) falls back to in-memory BM25."""
    terms = tokenize(query)
    if not terms: return []
    if db.bind.dialect.name == "postgresql":
        simple = literal_column("'simple'")
        vector = func.to_tsvector(simple, func.coalesce(Chunk.section, literal_column("''"))
                                  .op("||")(literal_column("' '")).op("||")(Chunk.text))
        async def run(words):
            q = func.to_tsquery(simple, " | ".join(words))
            stmt = (select(Chunk.id).where(Chunk.document_id.in_(allowed), vector.op("@@")(q))
                    .order_by(func.ts_rank_cd(vector, q).desc()).limit(limit))
            return (await db.scalars(stmt)).all()
    else:
        data = (await db.execute(select(Chunk.id, Chunk.section, Chunk.text).where(Chunk.document_id.in_(allowed)))).all()
        corpus = [tokenize(f"{s or ''} {text}") for _, s, text in data]
        async def run(words): return [data[h][0] for h in bm25(words, corpus)[:limit]]
    hits = await run(terms)
    if expand and hits:  # pseudo-relevance feedback
        texts = (await db.scalars(select(Chunk.text).where(Chunk.id.in_(hits[:3])))).all()
        extra = Counter(w for x in texts for w in tokenize(x) if w not in terms)
        hits = await run(terms + [w for w, _ in extra.most_common(5)])
    return list(hits)

def _rank(query, vector, dense, sparse, vectors, rows: dict, o) -> list[dict]:
    fused = rerank(query, rrf([dense, sparse])[:get_settings().rerank_candidates], rows)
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

@traceable(run_type="retriever", name="search",
           process_inputs=lambda i: {"query": i["options"].query, "mode": i["options"].mode},
           process_outputs=lambda o: {"documents": [{"page_content": r["text"], "type": "Document", "metadata": {"file": r["file_name"], "page": r["page"]}} for r in ((o.get("output") if isinstance(o, dict) else o) or [])]})
async def search(db, user_id: str, options) -> list[dict]:
    start = time.perf_counter()
    owned = select(Document.id).where(Document.id.in_(readable(user_id)))
    if options.document_ids:
        owned = owned.where(Document.id.in_(options.document_ids))
        found_ids = {str(i) for i in (await db.scalars(owned)).all()}
        missing = {str(i) for i in options.document_ids} - found_ids
        if missing:
            log.warning("unknown_document", extra={"ctx": {"user_id": user_id, "missing": sorted(missing)}})
            raise UnknownDocument()
    allowed = owned.where(Document.status == "indexed")
    query = rewrite(options.query, options.history)
    dense, sparse = [], []
    vector = (await asyncio.to_thread(embed, [query], "query"))[0]
    if options.mode != "bm25":
        ids = list((await db.scalars(allowed)).all())  # own and shared documents
        found = await asyncio.to_thread(store.search, vector, None, ids) if ids else []
        dense = [(i, v) for i, similarity, v in found if similarity >= options.threshold]
    if options.mode != "dense":
        sparse = await keyword_search(db, allowed, query, options.expand)
    q = (select(Chunk, Document.file_name).join(Document)  # ownership is re-checked here
         .where(Chunk.id.in_([i for i, _ in dense] + sparse), Document.id.in_(allowed)))
    rows = {c.id: (c, name) for c, name in (await db.execute(q)).all()}
    results = await asyncio.to_thread(_rank, query, vector, [i for i, _ in dense if i in rows],
                                      [i for i in sparse if i in rows], dict(dense), rows, options) if rows else []
    log.info("retrieval", extra={"ctx": {"user_id": user_id, "results": len(results),
                                         "ms": round((time.perf_counter() - start) * 1000, 1)}})
    return results