import os, tempfile
os.environ.update(TASKS_INLINE="true", STORAGE_DIR=tempfile.mkdtemp(),
                  EMBEDDING_PROVIDER="hash", RERANKER_MODEL="none", RATE_LIMIT_AUTH="1000", RATE_LIMIT_API="1000", CHROMA_PERSIST_DIRECTORY=tempfile.mkdtemp())
