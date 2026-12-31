import asyncio
from app.core.config import get_settings
from app.services import answer_service as answers, llm_service

async def collect(gen): return "".join([t async for t in gen])

def test_no_sources_means_no_model_call(monkeypatch):
    monkeypatch.setattr(llm_service, "stream", None)  # would fail if called
    assert asyncio.run(collect(answers.generate([], [], "u", {}))) == answers.NO_ANSWER

def test_warnings():
    run = lambda text, usage: asyncio.run(answers.finish([{"x": text}], [{"text": "a"}], "u", usage, text))
    assert run("fine [S1]", {}) == []
    assert len(run("bad [S9]", {"truncated": True})) == 2

def test_fallback(monkeypatch):
    async def call(provider, *args):
        if provider == "openai": raise TimeoutError
        yield "from fallback"
    monkeypatch.setattr(llm_service, "_call", call)
    monkeypatch.setattr(get_settings(), "llm_provider", "openai")
    monkeypatch.setattr(get_settings(), "fallback_provider", "anthropic")
    assert asyncio.run(collect(llm_service.stream([], {}))) == "from fallback"
