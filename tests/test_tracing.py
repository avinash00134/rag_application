import asyncio, os
import langsmith
import requests
from langchain_core.tracers.langchain import wait_for_all_tracers
from sqlalchemy.ext.asyncio import async_sessionmaker
from test_auth import c, head, user
from app.api.v1.retrieval import SearchOptions
from app.core import tracing
from app.core.config import get_settings
from app.database import get_engine
from app.services import rag_graph

def test_runs_are_recorded_and_masked(monkeypatch):
    t = user("t1@example.com")
    uid = c.get("/api/v1/auth/me", headers=head(t)).json()["id"]
    c.post("/api/v1/documents/upload", headers=head(t),
           files={"file": ("p.txt", b"Contact ravi.k@example.com about rent.")})

    sent = []

    def capture(*a, **k):  # fake server: nothing leaves your machine
        data = k.get("data") or k.get("json") or ""
        data = data.read() if hasattr(data, "read") else data
        sent.append(data.decode("utf-8", "replace") if isinstance(data, bytes) else str(data))
        response = requests.Response()
        response.status_code = 200
        response._content = b"{}"
        return response

    class SyncClient(langsmith.Client):  # no background batching, only in this test
        def __init__(self, **kwargs):
            super().__init__(auto_batch_tracing=False, **kwargs)
            self.session.request = capture

    monkeypatch.setattr(langsmith, "Client", SyncClient)
    s = get_settings()
    monkeypatch.setattr(s, "langsmith_tracing", True)
    monkeypatch.setattr(s, "langsmith_api_key", "test-key")
    monkeypatch.setattr(s, "langsmith_hide_content", False)  # ignore the .env value
    tracing.client.cache_clear()
    tracing.setup()

    async def run():
        async with async_sessionmaker(get_engine())() as db:
            await rag_graph.gather(db, uid, SearchOptions(query="rent ravi.k@example.com"), "rent")

    try:
        asyncio.run(run())
        wait_for_all_tracers()
    finally:
        langsmith.configure(client=None, enabled=False, project_name=None)
        os.environ["LANGSMITH_TRACING"] = "false"
        tracing.client.cache_clear()

    everything = " ".join(sent)
    assert "search" in everything and "LangGraph" in everything
    assert "ravi.k@example.com" not in everything and "EMAIL_REDACTED" in everything

