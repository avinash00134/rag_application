from langsmith import traceable
import asyncio, hashlib, io, logging, zipfile
from pathlib import Path
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker
from app.core.config import get_settings
from app.core.exceptions import AppError, Conflict
from app.database import get_engine
from app.models.document import Document
from app.models.user import new_id
from app.services.extraction_service import PARSERS, extract
from app.services.indexing_service import index
from app.services.malware_service import scan

log = logging.getLogger("rag.documents")
MAGIC = {"pdf": [b"%PDF"], "png": [b"\x89PNG"], "jpg": [b"\xff\xd8\xff"], "jpeg": [b"\xff\xd8\xff"],
         "tiff": [b"II*\0", b"MM\0*"], "doc": [b"\xd0\xcf\x11\xe0"], "xls": [b"\xd0\xcf\x11\xe0"],
         "docx": [b"PK"], "xlsx": [b"PK"], "pptx": [b"PK"]}

def validate(name: str, data: bytes) -> str:
    ext = Path(name).suffix.lower().lstrip(".")
    if ext not in PARSERS: raise AppError(f"Unsupported file type: .{ext}")
    if not data: raise AppError("File is empty")
    if len(data) > get_settings().max_file_mb * 1_048_576: raise AppError("File is too large")
    if ext in MAGIC:
        if not data.startswith(tuple(MAGIC[ext])): raise AppError("Content does not match the file extension")
    elif b"\0" in data and data[:2] not in (b"\xff\xfe", b"\xfe\xff"):
        raise AppError("Binary content in a text file")
    if ext in ("docx", "xlsx", "pptx"):
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                if sum(i.file_size for i in z.infolist()) > 200 * 1_048_576: raise AppError("Archive expands too large")
        except zipfile.BadZipFile: raise AppError("Corrupted file")
    return ext

def path_for(d: Document) -> Path:
    return Path(get_settings().storage_dir) / d.user_id / f"{d.id}.{d.file_type}"

async def save(db, user_id: str, name: str, data: bytes) -> Document:
    ext = validate(name, data)
    await asyncio.to_thread(scan, data)
    d = Document(id=new_id(), user_id=user_id, file_name=Path(name).name[-255:], file_type=ext,
                 size=len(data), sha256=hashlib.sha256(data).hexdigest())
    db.add(d)
    try: await db.commit()
    except IntegrityError:
        await db.rollback()
        raise Conflict("Duplicate document")
    target = path_for(d); target.parent.mkdir(parents=True, exist_ok=True)
    await asyncio.to_thread(target.write_bytes, data)
    return d

@traceable(name="process_document")
async def process(document_id: str) -> None:
    async with async_sessionmaker(get_engine(), expire_on_commit=False)() as db:
        claim = await db.execute(update(Document).where(Document.id == document_id, Document.status == "queued")
                                 .values(status="processing", error=None))
        await db.commit()
        if claim.rowcount != 1: return
        d = await db.get(Document, document_id)
        try:
            d.segments = await asyncio.to_thread(extract, path_for(d)); d.status = "extracted"
            await db.commit()
            await index(db, d); d.status = "indexed"
        except Exception as e:
            await db.rollback(); await db.refresh(d)
            log.error("processing_failed", exc_info=True, extra={"ctx": {"document_id": d.id}})
            d.status, d.error = "failed", (str(e) if type(e) is ValueError else "Could not read this document")[:500]
        await db.commit()
