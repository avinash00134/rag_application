import asyncio
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import async_sessionmaker
from app.database import get_engine
from app.models.document import Document
from app.services.document_service import process

async def main():
    async with async_sessionmaker(get_engine())() as db:
        ids = (await db.scalars(select(Document.id).where(Document.status.in_(["indexed", "failed", "extracted"])))).all()
    for n, document_id in enumerate(ids, 1):
        async with get_engine().begin() as c:
            await c.execute(update(Document).where(Document.id == document_id).values(status="queued"))
        await process(document_id)
        async with get_engine().connect() as c:
            status = await c.scalar(select(Document.status).where(Document.id == document_id))
        print(f"{n}/{len(ids)} {document_id}: {status}")

asyncio.run(main())
