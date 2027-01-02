# Run: arq app.workers.document_worker.WorkerSettings
from arq.connections import RedisSettings
from sqlalchemy import select, update
from app.database import get_engine
from app.models.document import Document
from app.core.config import get_settings
from app.core import tracing
from app.core.logging import setup_logging
from app.services.document_service import process

async def process_document(ctx, document_id: str): await process(document_id)

async def startup(ctx):
    """Re-queues jobs a crashed worker left behind. Assumes a single worker."""
    setup_logging(get_settings().log_dir)
    tracing.setup()
    async with get_engine().begin() as c:
        await c.execute(update(Document).where(Document.status == "processing").values(status="queued"))
        ids = (await c.execute(select(Document.id).where(Document.status == "queued"))).scalars().all()
    for i in ids: await ctx["redis"].enqueue_job("process_document", i)

class WorkerSettings:
    functions = [process_document]
    on_startup = startup
    redis_settings = RedisSettings.from_dsn(get_settings().redis_url)
    job_timeout = 600
