"""Edits existing files in place, keeping your other changes. Run once: python -m scripts.add_organisations"""
import shutil, sys
from pathlib import Path

IMPORT = "from app.services.access_service import readable\n"
EDITS = {
    "app/services/retrieval_service.py": [
        ("    owned = select(Document.id).where(Document.user_id == user_id)\n",
         "    owned = select(Document.id).where(Document.id.in_(readable(user_id)))\n"),
        ("        found = await asyncio.to_thread(store.search, vector, user_id, options.document_ids)\n",
         "        ids = list((await db.scalars(allowed)).all())  # own and shared documents\n"
         "        found = await asyncio.to_thread(store.search, vector, None, ids) if ids else []\n")],
    "app/services/vector_store_service.py": [
        ('    """(chunk_id, cosine similarity, vector), best first. Always filtered by user."""\n',
         '    """(chunk_id, cosine similarity, vector), best first. Always filtered by user or document."""\n'
         '    if not (user_id or document_ids): raise ValueError("Refusing an unfiltered search")\n'),
        ('    where = {"user_id": user_id}\n    if document_ids: where = {"$and": [where, {"document_id": {"$in": document_ids}}]}\n',
         '    wanted = {"document_id": {"$in": document_ids}}\n'
         '    where = wanted if not user_id else {"$and": [{"user_id": user_id}, wanted]} if document_ids else {"user_id": user_id}\n')],
    "app/services/rag_graph.py": [
        ('         .where(Document.user_id == user_id, Document.status == "indexed")\n',
         '         .where(Document.id.in_(readable(user_id)), Document.status == "indexed")\n'),
        ("select(Document.status, Document.error).where(Document.user_id == user_id)",
         "select(Document.status, Document.error, Document.user_id).where(Document.id.in_(readable(user_id)))"),
        ('for status, _ in rows', 'for status, _, _ in rows'),
        ('for status, error in rows', 'for status, error, _ in rows'),
        ("    if not await asyncio.to_thread(vector_store_service.count, user_id):\n",
         '    owners = {o for status, _, o in rows if status == "indexed"}\n'
         "    if not any([await asyncio.to_thread(vector_store_service.count, o) for o in owners]):\n")],
    "app/main.py": [
        ("app = FastAPI(", "app = FastAPI("),
        ('@app.get("/health")\n', 'app.include_router(organisations.router)\n\n@app.get("/health")\n')],
}

new = {}
for name, edits in EDITS.items():
    text = Path(name).read_text(encoding="utf-8")
    if "access_service" in text or "organisations.router" in text: continue  # already applied
    for old, replacement in edits:
        if old not in text: sys.exit(f"Nothing changed. {name} differs from what is expected near: {old.strip()[:70]}")
        text = text.replace(old, replacement, 1)
    new[name] = ("from app.api.v1 import organisations\n" if name == "app/main.py" else
                 "" if "vector_store" in name else IMPORT) + text
for name, text in new.items():
    shutil.copy(name, name + ".bak")
    Path(name).write_text(text, encoding="utf-8")
print("Updated:", ", ".join(new) or "nothing (already applied)")
