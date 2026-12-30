import os, tempfile
os.environ.update(TASKS_INLINE="true", STORAGE_DIR=tempfile.mkdtemp(),
                  EMBEDDING_PROVIDER="hash", RERANKER_MODEL="none", CHROMA_PERSIST_DIRECTORY=tempfile.mkdtemp())
