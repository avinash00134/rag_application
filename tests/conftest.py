import os, tempfile
os.environ.update(TASKS_INLINE="true", STORAGE_DIR=tempfile.mkdtemp(),
                  EMBEDDING_PROVIDER="hash", CHROMA_PERSIST_DIRECTORY=tempfile.mkdtemp())
