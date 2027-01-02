import asyncio
from app.core.config import get_settings
from app.services import answer_service as answers, llm_service

async def collect(gen): return "".join([t async for t in gen])

def test_no_sources_means_no_model_call(monkeypatch):
    monkeypatch.setattr(llm_service, "stream", None)  # would fail if called
    assert asyncio.run(collect(answers.generate([], [], "u", {}))) == answers.NO_ANSWER

def test_warnings(monkeypatch):
    monkeypatch.setattr(get_settings(), "verify_answers", False)  # no real model call
    chunks = [{"text": "a", "file_name": "a.txt", "page": None}]
    run = lambda text, usage: asyncio.run(answers.finish([{"x": text}], chunks, "u", usage, text))
    assert run("fine [a.txt]", {}) == []
    assert len(run("bad [nope.txt]", {"truncated": True})) == 2

def test_fallback(monkeypatch):
    async def call(model, *args):
        if model == get_settings().llm_model: raise TimeoutError
        yield "from fallback"
    monkeypatch.setattr(llm_service, "_call", call)
    assert asyncio.run(collect(llm_service.stream([], {}))) == "from fallback"
