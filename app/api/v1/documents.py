import asyncio, logging
from datetime import datetime
from arq import create_pool
from arq.connections import RedisSettings
from fastapi import APIRouter, BackgroundTasks, Depends, File, Query, UploadFile
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from app.api.v1.deps import current_auth
from app.core.config import get_settings
from app.core.exceptions import AppError, Conflict
from app.database import get_db
from app.models.document import Document
from app.services import document_service as service
from app.services.audit_service import record
from app.services import vector_store_service

router = APIRouter(prefix="/api/v1/documents", tags=["documents"])

class NotFound(AppError): status, message = 404, "Document not found"

class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    file_name: str
    file_type: str
    size: int
    status: str
    error: str | None
    created_at: datetime

class Rename(BaseModel): file_name: str = Field(min_length=1, max_length=255)

async def owned(document_id: str, auth=Depends(current_auth), db=Depends(get_db)):
    d = await db.scalar(select(Document).where(Document.id == document_id, Document.user_id == auth[0].id))
    if not d: raise NotFound()
    return d, db

async def enqueue(document_id: str, tasks: BackgroundTasks):
    s = get_settings()
    if s.tasks_inline: return tasks.add_task(service.process, document_id)
    try:
        redis = await create_pool(RedisSettings.from_dsn(s.redis_url))
        try: await redis.enqueue_job("process_document", document_id)
        finally: await redis.aclose()
    except Exception:  # keep the upload: process it here instead
        logging.getLogger("rag.api").error("queue_unavailable", exc_info=True)
        tasks.add_task(service.process, document_id)

async def store(file: UploadFile, user_id: str, db, tasks):
    data = await file.read(get_settings().max_file_mb * 1_048_576 + 1)
    d = await service.save(db, user_id, file.filename or "", data)
    await record(db, user_id, "document_uploaded", d.id)
    await enqueue(d.id, tasks)
    return DocumentOut.model_validate(d)

@router.post("/upload", status_code=202, response_model=DocumentOut)
async def upload(tasks: BackgroundTasks, file: UploadFile, auth=Depends(current_auth), db=Depends(get_db)):
    return await store(file, auth[0].id, db, tasks)

@router.post("/upload/bulk", status_code=202)
async def bulk(tasks: BackgroundTasks, files: list[UploadFile] = File(...), auth=Depends(current_auth), db=Depends(get_db)):
    if len(files) > get_settings().max_files: raise AppError("Too many files")
    user_id, results = auth[0].id, []
    for f in files:
        try: results.append({"file_name": f.filename, "document": await store(f, user_id, db, tasks)})
        except AppError as e: results.append({"file_name": f.filename, "error": e.message})
    return results

@router.get("", response_model=list[DocumentOut])
async def list_documents(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0),
                         auth=Depends(current_auth), db=Depends(get_db)):
    q = select(Document).where(Document.user_id == auth[0].id).order_by(Document.created_at.desc())
    return (await db.scalars(q.limit(limit).offset(offset))).all()

@router.get("/{document_id}", response_model=DocumentOut)
async def get_one(o=Depends(owned)): return o[0]

@router.get("/{document_id}/status")
async def status(o=Depends(owned)): return {"status": o[0].status, "error": o[0].error}

@router.get("/{document_id}/extracted-text")
async def text(o=Depends(owned)): return {"status": o[0].status, "segments": o[0].segments}

@router.patch("/{document_id}", response_model=DocumentOut)
async def rename(body: Rename, o=Depends(owned)):
    d, db = o; d.file_name = body.file_name; await db.commit()
    return d

@router.post("/{document_id}/reprocess", status_code=202)
async def reprocess(tasks: BackgroundTasks, o=Depends(owned)):
    d, db = o
    if d.status == "processing": raise Conflict("Already processing")
    d.status = "queued"; await db.commit()
    await enqueue(d.id, tasks)
    return {"status": "queued"}

@router.delete("/{document_id}", status_code=204)
async def delete(o=Depends(owned)):
    d, db = o; path = service.path_for(d)
    await asyncio.to_thread(vector_store_service.delete, document_id=d.id)
    await db.delete(d); await record(db, d.user_id, "document_deleted", d.id)
    path.unlink(missing_ok=True)
