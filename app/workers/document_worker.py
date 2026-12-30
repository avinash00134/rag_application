# Run: arq app.workers.document_worker.WorkerSettings
from arq.connections import RedisSettings
from app.core.config import get_settings
from app.core.logging import setup_logging
from app.services.document_service import process

async def process_document(ctx, document_id: str): await process(document_id)

async def startup(ctx): setup_logging(get_settings().log_dir)

class WorkerSettings:
    functions = [process_document]
    on_startup = startup
    redis_settings = RedisSettings.from_dsn(get_settings().redis_url)
    job_timeout = 600
