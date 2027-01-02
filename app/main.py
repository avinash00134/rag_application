from app.api.v1 import organisations
import logging, time, uuid
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from app.services.embedding_service import embed
from app.services.retrieval_service import _reranker
from fastapi.responses import JSONResponse, PlainTextResponse
from app.core import metrics
from sqlalchemy import text
from app.api.v1 import auth, documents, indexing, retrieval, conversations, prompts, security, chat
from app.core.config import get_settings
from app.core import tracing
from app.core.exceptions import AppError
from app.core.logging import request_id, setup_logging
from app.database import get_engine
from app.services.security_service import allow

setup_logging(get_settings().log_dir)
tracing.setup()
async def warm_up():
    try:
        await asyncio.to_thread(embed, ["warm up"], "query")
        if get_settings().reranker_model != "none": await asyncio.to_thread(_reranker)
    except Exception:
        logging.getLogger("rag.api").error("warm_up_failed", exc_info=True)

@asynccontextmanager
async def lifespan(app):
    await warm_up()
    yield

app = FastAPI(title="Multi-Document RAG", version="0.1.0", lifespan=lifespan)
app.include_router(auth.router)
app.include_router(indexing.router)
app.include_router(documents.router)
app.include_router(retrieval.router)
app.include_router(conversations.router)
app.include_router(prompts.router)
app.include_router(security.router)
app.include_router(chat.router)

@app.middleware("http")
async def rate_limit(request: Request, call_next):
    s, path = get_settings(), request.url.path
    if path.startswith("/api/"):
        group = "auth" if path.startswith("/api/v1/auth/") else "api"
        ip = request.client.host if request.client else "unknown"
        if not await allow(f"{group}:{ip}", s.rate_limit_auth if group == "auth" else s.rate_limit_api):
            logging.getLogger("rag.security").warning("rate_limited", extra={"ctx": {"path": path}})
            return JSONResponse({"error": "Too many requests"}, 429, headers={"Retry-After": "60"})
    return await call_next(request)

@app.middleware("http")
async def observe(request: Request, call_next):
    rid = str(uuid.uuid4()); request_id.set(rid); start = time.perf_counter()
    try: response = await call_next(request)
    except Exception:
        logging.getLogger("rag.api").error("unhandled", exc_info=True)
        response = JSONResponse({"error": "Internal server error", "request_id": rid}, 500)
    response.headers["X-Request-ID"] = rid
    metrics.record(response.status_code, time.perf_counter() - start)
    logging.getLogger("rag.api").info("request", extra={"ctx": {"path": request.url.path, "status": response.status_code,
        "ms": round((time.perf_counter() - start) * 1000, 1)}})
    return response

@app.exception_handler(AppError)
async def app_error(_: Request, e: AppError):
    return JSONResponse({"error": e.message, "request_id": request_id.get()}, e.status)

@app.get("/metrics", response_class=PlainTextResponse)
async def prometheus(): return metrics.render()

app.include_router(organisations.router)

@app.get("/health")
@app.get("/health/live")
async def live(): return {"status": "ok"}

@app.get("/health/ready")
async def ready():
    try:
        async with get_engine().connect() as c: await c.execute(text("SELECT 1"))
    except Exception:
        logging.getLogger("rag.api").error("db_unavailable", exc_info=True)
        return JSONResponse({"status": "unavailable"}, 503)
    return {"status": "ready"}

from app.api.v1 import session, sso
from app.core.cookies import CookieAuth
app.include_router(session.router)
app.include_router(sso.router)
app.add_middleware(CookieAuth)
