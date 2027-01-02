import os, tempfile
os.environ.update(TASKS_INLINE="true", STORAGE_DIR=tempfile.mkdtemp(),
                  EMBEDDING_PROVIDER="hash", RERANKER_MODEL="none", LLM_PROVIDER="echo", RATE_LIMIT_AUTH="1000", RATE_LIMIT_API="1000", CHROMA_PERSIST_DIRECTORY=tempfile.mkdtemp())

if os.getenv("TEST_DATABASE_URL"):  # the test client uses a new event loop per request, so don't pool
    from functools import partial
    from sqlalchemy.pool import NullPool
    import app.database as database
    database.create_async_engine = partial(database.create_async_engine, poolclass=NullPool)

os.environ.update(EMBEDDING_QUERY_PREFIX="", EMBEDDING_DOCUMENT_PREFIX="")  # tests set their own
