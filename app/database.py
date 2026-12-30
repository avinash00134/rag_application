from functools import lru_cache
from sqlalchemy import event
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from app.core.config import get_settings

@lru_cache
def get_engine():
    engine = create_async_engine(get_settings().database_url, pool_pre_ping=True)
    if engine.dialect.name == "sqlite":
        event.listen(engine.sync_engine, "connect", lambda c, _: c.execute("PRAGMA foreign_keys=ON"))
    return engine

async def get_db():
    async with async_sessionmaker(get_engine(), expire_on_commit=False)() as db:
        yield db
