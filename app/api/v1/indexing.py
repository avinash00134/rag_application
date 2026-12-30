import asyncio
from typing import Literal
from fastapi import APIRouter, BackgroundTasks, Depends, Query
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import func, select
from app.api.v1.deps import current_auth
from app.api.v1.documents import enqueue, owned
from app.core.exceptions import Conflict
from app.database import get_db
from app.models.chunk import Chunk
from app.models.document import Document
from app.services import indexing_service, vector_store_service as store
from app.services.chunking_service import STRATEGIES

router = APIRouter(prefix="/api/v1/documents", tags=["indexing"])

class Options(BaseModel):
    strategy: Literal[STRATEGIES] = "recursive"
    size: int = Field(1000, ge=200, le=4000)
    overlap: int = Field(150, ge=0)

    @model_validator(mode="after")
    def check(self):
        if self.overlap >= self.size / 2: raise ValueError("overlap must be under half of size")
        return self

@router.get("/stats")
async def stats(auth=Depends(current_auth), db=Depends(get_db)):
    q = select(func.count(Chunk.id), func.coalesce(func.sum(Chunk.tokens), 0)).join(Document).where(Document.user_id == auth[0].id)
    chunks, tokens = (await db.execute(q)).one()
    await asyncio.to_thread(store.client().heartbeat)
    vectors = await asyncio.to_thread(lambda: len(store.collection().get(where={"user_id": auth[0].id}, include=[])["ids"]))
    return {"chunks": chunks, "tokens": tokens, "vectors": vectors, "healthy": True}

@router.post("/{document_id}/chunks/preview")
async def preview(body: Options, o=Depends(owned)):
    if not o[0].segments: raise Conflict("Document has no extracted text yet")
    chunks = await asyncio.to_thread(indexing_service.build, o[0], body.model_dump())
    return {"total": len(chunks), "chunks": chunks[:20]}

@router.post("/{document_id}/index", status_code=202)
async def reindex(body: Options, tasks: BackgroundTasks, o=Depends(owned)):
    d, db = o
    if d.status in ("queued", "processing"): raise Conflict("Already processing")
    d.chunk_options, d.status = body.model_dump(), "queued"; await db.commit()
    await enqueue(d.id, tasks)
    return {"status": "queued"}

@router.get("/{document_id}/chunks")
async def chunks(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0), o=Depends(owned)):
    d, db = o
    q = select(Chunk).where(Chunk.document_id == d.id).order_by(Chunk.position).limit(limit).offset(offset)
    return [{"id": c.id, "page": c.page, "section": c.section, "tokens": c.tokens, "text": c.text}
            for c in (await db.scalars(q)).all()]
