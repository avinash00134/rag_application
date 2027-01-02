# Schedule daily: python -m scripts.purge   (deletes chat messages older than RETENTION_DAYS)
import asyncio
from datetime import datetime, timedelta, timezone
from sqlalchemy import delete, update
from app.core.config import get_settings
from app.database import get_engine
from app.models.conversation import Message, Thread

async def main():
    days = get_settings().retention_days
    if days <= 0: return print("RETENTION_DAYS is 0: nothing to delete")
    async with get_engine().begin() as c:
        r = await c.execute(delete(Message).where(Message.created_at < datetime.now(timezone.utc) - timedelta(days=days)))
        await c.execute(update(Thread).values(summary=""))  # summaries may hold old content
    print(f"Deleted {r.rowcount} messages")

asyncio.run(main())
