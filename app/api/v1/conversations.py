from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy import delete, select, update
from app.api.v1.deps import current_auth
from app.core.exceptions import AppError
from app.database import get_db
from app.models.conversation import Conversation, Message, Thread
from app.services.memory_service import add_message
from app.services.pii_service import mask
from app.services.security_service import check_input

router = APIRouter(prefix="/api/v1/conversations", tags=["conversations"])

class Missing(AppError): status, message = 404, "Not found"
class Create(BaseModel):
    title: str = Field("New conversation", min_length=1, max_length=200)
    domain: str = Field("general", min_length=1, max_length=50)
class Update(BaseModel):
    title: str | None = Field(None, min_length=1, max_length=200)
    domain: str | None = Field(None, min_length=1, max_length=50)
class NewMessage(BaseModel):
    thread_id: str
    content: str = Field(min_length=1, max_length=8000)

async def owned(conversation_id: str, auth=Depends(current_auth), db=Depends(get_db)):
    c = await db.scalar(select(Conversation).where(Conversation.id == conversation_id, Conversation.user_id == auth[0].id))
    if not c: raise Missing()
    return c, db

async def thread_of(db, conversation, thread_id: str) -> Thread:
    t = await db.get(Thread, thread_id)
    if not t or t.conversation_id != conversation.id: raise Missing()
    return t

def out(c): return {"id": c.id, "title": c.title, "domain": c.domain, "created_at": c.created_at}

@router.post("", status_code=201)
async def create(body: Create, auth=Depends(current_auth), db=Depends(get_db)):
    c = Conversation(user_id=auth[0].id, **body.model_dump()); db.add(c); await db.flush()
    t = Thread(conversation_id=c.id); db.add(t); await db.commit()
    return {**out(c), "thread_id": t.id}

@router.get("")
async def list_all(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0),
                   auth=Depends(current_auth), db=Depends(get_db)):
    q = select(Conversation).where(Conversation.user_id == auth[0].id).order_by(Conversation.created_at.desc())
    return [out(c) for c in (await db.scalars(q.limit(limit).offset(offset))).all()]

@router.get("/{conversation_id}")
async def get_one(o=Depends(owned)):
    c, db = o
    threads = (await db.scalars(select(Thread.id).where(Thread.conversation_id == c.id))).all()
    return {**out(c), "thread_ids": threads}

@router.patch("/{conversation_id}")
async def change(body: Update, o=Depends(owned)):
    c, db = o
    for k, v in body.model_dump(exclude_none=True).items(): setattr(c, k, v)
    await db.commit()
    return out(c)

@router.delete("/{conversation_id}", status_code=204)
async def remove(o=Depends(owned)):
    c, db = o; await db.delete(c); await db.commit()

@router.post("/{conversation_id}/threads", status_code=201)
async def new_thread(o=Depends(owned)):
    c, db = o; t = Thread(conversation_id=c.id); db.add(t); await db.commit()
    return {"thread_id": t.id}

@router.post("/{conversation_id}/messages", status_code=201)
async def post_message(body: NewMessage, o=Depends(owned)):
    c, db = o; await thread_of(db, c, body.thread_id)
    m = await add_message(db, body.thread_id, "user", mask(check_input(body.content)))  # other roles are server-only
    return {"id": m.id}

@router.get("/{conversation_id}/messages")
async def history(thread_id: str, limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0), o=Depends(owned)):
    c, db = o; await thread_of(db, c, thread_id)
    q = select(Message).where(Message.thread_id == thread_id).order_by(Message.id).limit(limit).offset(offset)
    return [{"id": m.id, "role": m.role, "content": m.content, "sources": m.sources, "created_at": m.created_at}
            for m in (await db.scalars(q)).all()]

@router.delete("/{conversation_id}/messages", status_code=204)
async def clear(o=Depends(owned)):
    c, db = o; ids = select(Thread.id).where(Thread.conversation_id == c.id)
    await db.execute(delete(Message).where(Message.thread_id.in_(ids)))
    await db.execute(update(Thread).where(Thread.conversation_id == c.id).values(summary="", summarized_until=0))
    await db.commit()
