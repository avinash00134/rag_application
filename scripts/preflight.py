import asyncio, re, shutil, socket, sys
from pathlib import Path

results = []

def redact(text: str) -> str:
    return re.sub(r"(sk-|lsv2_)[\w*-]+|(?<=://)[^@/\s]+@", "[hidden]", text)[:200]

async def check(name, fn, required=True):
    try:
        note, state = await fn() or "", "PASS"
    except Exception as e:
        note, state = redact(f"{type(e).__name__}: {e}"), "FAIL" if required else "WARN"
    results.append(state)
    print(f"{state:5} {name:22} {note}")

def code_marker(path: str, text: str):
    async def fn():
        p = Path(path)
        if not p.exists() or text not in p.read_text(encoding="utf-8"): raise RuntimeError(f"'{text}' not found in {path}")
    return fn

async def main() -> int:
    for name, path, text in [
        ("upgrade: retrieval", "app/services/vector_store_service.py", "def search("),
        ("upgrade: prompting", "app/services/prompt_service.py", "PROMPT_VERSION"),
        ("upgrade: generation", "app/services/rag_graph.py", "def gather("),
        ("upgrade: documents", "app/services/malware_service.py", "def scan("),
        ("upgrade: security", "app/services/audit_service.py", "def record("),
        ("upgrade: safety", "app/services/safety_evaluation.py", "evaluate_safety"),
        ("upgrade: speed", "app/main.py", "warm_up"),
    ]:
        await check(name, code_marker(path, text))

    from sqlalchemy import text
    from app.core.config import get_settings
    s = get_settings()

    async def database():
        from alembic.config import Config
        from alembic.script import ScriptDirectory
        from app.database import get_engine
        async with get_engine().connect() as c:
            current = (await c.execute(text("SELECT version_num FROM alembic_version"))).scalar()
            rows = (await c.execute(text("SELECT status, count(*) FROM documents GROUP BY status"))).all()
            kind = c.dialect.name
        head = ScriptDirectory.from_config(Config("alembic.ini")).get_current_head()
        if current != head: raise RuntimeError(f"migration {current}, latest {head}: run 'alembic upgrade head'")
        return f"{kind}, documents: {dict((a, b) for a, b in rows) or 'none'}"

    async def embedding():
        from app.services.embedding_service import embed
        return f"{s.embedding_model}, {len((await asyncio.to_thread(embed, ['test']))[0])} dimensions"

    async def reranker():
        if s.reranker_model == "none": return "turned off"
        from app.services.retrieval_service import _reranker
        await asyncio.to_thread(_reranker)
        return s.reranker_model

    async def vectors():
        from app.services import vector_store_service as store
        await asyncio.to_thread(store.count, "preflight")
        return s.vector_store

    def model(name):
        async def fn():
            if s.llm_provider == "echo": raise RuntimeError("LLM_PROVIDER=echo is a fake model for tests")
            from app.services.llm_service import client
            await client().chat.completions.create(model=name, max_completion_tokens=2000,
                                                    messages=[{"role": "user", "content": "Reply with OK"}])
            return name
        return fn

    def program(name):
        async def fn():
            path = shutil.which(name)
            if not path: raise RuntimeError(f"{name} is not on PATH")
            return path
        return fn

    async def redis():
        from redis.asyncio import from_url
        await from_url(s.redis_url, socket_timeout=3).ping()

    async def clamav():
        socket.create_connection((s.clamav_host, s.clamav_port), timeout=5).close()

    await check("database", database)
    await check("embedding model", embedding)
    await check("reranker", reranker)
    await check("vector store", vectors)
    await check("OpenAI main model", model(s.llm_model))
    await check("OpenAI small model", model(s.llm_small_model or s.llm_model), required=False)
    if s.fallback_model: await check("OpenAI fallback", model(s.fallback_model), required=False)
    await check("OCR (tesseract)", program("tesseract"), required=False)
    await check(".doc (LibreOffice)", program("soffice"), required=False)
    if not s.tasks_inline or s.rate_limit_backend == "redis": await check("Redis", redis)
    if s.clamav_host: await check("ClamAV", clamav)

    print(f"\n{results.count('PASS')} passed, {results.count('FAIL')} failed, {results.count('WARN')} warnings")
    return int("FAIL" in results)

sys.exit(asyncio.run(main()))
