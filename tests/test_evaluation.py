import asyncio
from sqlalchemy.ext.asyncio import async_sessionmaker
from test_auth import c, head, user
from app.database import get_engine
from app.services import evaluation as ev, llm_service
from app.services.evaluation_runner import evaluate

def test_retrieval_scores():
    s = ev.retrieval_scores(["noise", "Alpha  here", "beta"], ["alpha here", "gamma"])
    assert (s["recall"], s["mrr"], s["hit_rate"]) == (0.5, 0.5, 1.0)
    sources = [{"file_name": "a.pdf", "page": 1}]
    assert ev.citation_accuracy("x [a.pdf, 1] y [b.pdf, 4]", sources) == 0.5

def test_judges_and_runner(monkeypatch):
    async def judge(instruction, text, max_tokens=500):
        return '{"claims": [{"supported": true}, {"supported": false}]}' if "claims" in instruction else '{"score": 8}'
    monkeypatch.setattr(llm_service, "complete", judge)
    t = user("e1@example.com")
    c.post("/api/v1/documents/upload", headers=head(t), files={"file": ("r.txt", b"The refund window is thirty days.")})
    uid = c.get("/api/v1/auth/me", headers=head(t)).json()["id"]
    async def run():
        async with async_sessionmaker(get_engine())() as db:
            return await evaluate(db, uid, [{"question": "refund window", "evidence": ["thirty days"], "reference": "30"}])
    report = asyncio.run(run())
    assert report["retrieval"]["bm25"]["recall"] == 1
    assert report["answers"]["faithfulness"] == 0.5 and report["answers"]["correctness"] == 0.8
