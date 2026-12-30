import asyncio
from alembic import context
from app.database import get_engine
from app.models.user import Base

def run(conn):
    context.configure(connection=conn, target_metadata=Base.metadata)
    with context.begin_transaction(): context.run_migrations()

async def main():
    async with get_engine().connect() as conn: await conn.run_sync(run)

asyncio.run(main())
