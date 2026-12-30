import logging, time, uuid
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text
from app.api.v1 import auth, documents, indexing, retrieval, conversations, prompts
from app.core.config import get_settings
from app.core.exceptions import AppError
from app.core.logging import request_id, setup_logging
from app.database import get_engine

setup_logging(get_settings().log_dir)
app = FastAPI(title="Multi-Document RAG", version="0.1.0")
app.include_router(auth.router)
app.include_router(indexing.router)
app.include_router(documents.router)
app.include_router(retrieval.router)
app.include_router(conversations.router)
app.include_router(prompts.router)

@app.middleware("http")
async def observe(request: Request, call_next):
    rid = str(uuid.uuid4()); request_id.set(rid); start = time.perf_counter()
    try: response = await call_next(request)
    except Exception:
        logging.getLogger("rag.api").error("unhandled", exc_info=True)
        response = JSONResponse({"error": "Internal server error", "request_id": rid}, 500)
    response.headers["X-Request-ID"] = rid
    logging.getLogger("rag.api").info("request", extra={"ctx": {"path": request.url.path, "status": response.status_code,
        "ms": round((time.perf_counter() - start) * 1000, 1)}})
    return response

@app.exception_handler(AppError)
async def app_error(_: Request, e: AppError):
    return JSONResponse({"error": e.message, "request_id": request_id.get()}, e.status)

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
