import asyncio
from sqlalchemy.ext.asyncio import async_sessionmaker
from test_auth import c, head, user
from app.api.v1.retrieval import SearchOptions
from app.database import get_engine
from app.services import rag_graph

def test_reason_and_small_document_fallback(monkeypatch):
    t = user("n1@example.com")
    uid = c.get("/api/v1/auth/me", headers=head(t)).json()["id"]
    async def run(fn):
        async with async_sessionmaker(get_engine())() as db: return await fn(db)
    assert "uploaded" in asyncio.run(run(lambda db: rag_graph.explain_empty(db, uid)))
    c.post("/api/v1/documents/upload", headers=head(t), files={"file": ("n.txt", b"Notice period is sixty days.")})
    async def nothing(*a): return []
    monkeypatch.setattr(rag_graph.retrieval_service, "search", nothing)
    chunks = asyncio.run(run(lambda db: rag_graph.gather(db, uid, SearchOptions(query="zzz"), "zzz")))
    assert chunks[0]["file_name"] == "n.txt"
