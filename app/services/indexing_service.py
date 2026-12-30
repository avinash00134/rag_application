import asyncio
from sqlalchemy import delete
from app.models.chunk import Chunk
from app.services import vector_store_service as store
from app.services.chunking_service import default_strategy, split
from app.services.preprocessing_service import preprocess

def build(doc, options: dict | None = None) -> list[dict]:
    o = {"strategy": default_strategy(doc.file_type), "size": 1000, "overlap": 150, **(options or {})}
    chunks = split(preprocess(doc.segments), o["strategy"], o["size"], o["overlap"])
    if not chunks: raise ValueError("No content left to index")
    return chunks

async def index(db, doc) -> None:
    data = await asyncio.to_thread(build, doc, doc.chunk_options)
    rows = [Chunk(id=f"{doc.id}:{n}", document_id=doc.id, position=n, **c) for n, c in enumerate(data)]
    await db.execute(delete(Chunk).where(Chunk.document_id == doc.id))
    db.add_all(rows)
    await asyncio.to_thread(store.upsert, doc, rows)
